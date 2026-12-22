import json
import time
import dht
import machine
from machine import Pin, PWM, time_pulse_us
import network
from umqtt.simple import MQTTClient
import ubinascii

# 嘗試匯入外部設定檔，若無設定檔則進入純離線防呆模式
try:
    import wifi_config as cfg
    STUDENT_ID = cfg.STUDENT_ID
    WIFI_SSID = cfg.WIFI_SSID
    WIFI_PASS = cfg.WIFI_PASS
    MQTT_BROKER = cfg.MQTT_BROKER
    MQTT_PORT = cfg.MQTT_PORT
    MQTT_USER = cfg.MQTT_USER
    MQTT_PASS = cfg.MQTT_PASS
    HAS_CONFIG = True
except ImportError:
    print("警告：找不到 wifi_config.py，系統將以純離線模式運作。")
    STUDENT_ID = "D1515418"
    HAS_CONFIG = False

# 1. 硬體腳位與參數設定
CLIENT_ID = b"esp32-" + ubinascii.hexlify(machine.unique_id())
TOPIC_PUB = (STUDENT_ID + "/aita/esp32/fridge/status").encode()
TOPIC_SUB = (STUDENT_ID + "/aita/esp32/fridge/cmd").encode()
INTERVAL = 1
CLOSE_DIST_CM = 20.0
ALERT_SECONDS = 6

TRIG = Pin(5, Pin.OUT)
ECHO = Pin(18, Pin.IN)
DHT_SENSOR = dht.DHT11(Pin(15))

# 蜂鳴器採用 PWM 頻率驅動（2000Hz），開機設為 0（安靜）
BUZZER = PWM(Pin(25), freq=2000)
BUZZER.duty(0)

close_sec = 0
is_muted = False

# 2. 初始化 Wi-Fi 網卡
wlan = network.WLAN(network.STA_IF)
if HAS_CONFIG:
    wlan.active(False)
    time.sleep(0.5)
    wlan.active(True)
    wlan.connect(WIFI_SSID, WIFI_PASS)


def on_message(topic, msg):
    """處理從 MQTT 訂閱收到的遠端控制指令"""
    global is_muted
    try:
        command = msg.decode("utf-8").strip()
        if command == "mute_alarm":
            is_muted = True
            BUZZER.duty(0)
            print("收到遠端靜音指令！")
    except Exception as e:
        print("解析 MQTT 指令失敗:", repr(e))


def try_mqtt_connect():
    """嘗試建立 MQTT 連線並訂閱指令主題"""
    if not HAS_CONFIG or not wlan.isconnected():
        return None
    try:
        c = MQTTClient(
            CLIENT_ID,
            MQTT_BROKER,
            port=MQTT_PORT,
            user=MQTT_USER,
            password=MQTT_PASS,
            keepalive=60,
        )
        c.set_callback(on_message)
        c.connect()
        c.subscribe(TOPIC_SUB)
        print("MQTT 連線成功！IP:", wlan.ifconfig()[0])
        return c
    except Exception as e:
        print("MQTT 連線失敗，詳細原因:", repr(e))
        return None


def read_distance():
    """讀取 HC-SR04 超聲波距離（公分），異常時回傳 None"""
    try:
        TRIG.value(0)
        time.sleep_us(2)
        TRIG.value(1)
        time.sleep_us(10)
        TRIG.value(0)
        t = time_pulse_us(ECHO, 1, 30000)
        if t < 0:
            return None
        return round((t / 2) * 0.0343, 1)
    except Exception:
        return None


def main():
    """主控制迴圈：讀取感測器、判斷警報條件並透過 MQTT 同步狀態"""
    global close_sec, is_muted
    client = try_mqtt_connect()

    while True:
        # 1. 讀取溫濕度與距離感測器
        t, h = None, None
        try:
            DHT_SENSOR.measure()
            t = DHT_SENSOR.temperature()
            h = DHT_SENSOR.humidity()
        except Exception:
            pass

        dist = read_distance()

        # 2. 判斷靠近秒數與蜂鳴器控制（離線時仍正常運作）
        if dist is not None:
            if dist < CLOSE_DIST_CM:
                close_sec += INTERVAL
            else:
                close_sec = 0
                is_muted = False

        alarm = (close_sec >= ALERT_SECONDS) and (not is_muted)
        BUZZER.duty(30 if alarm else 0)

        # 3. 嘗試收發 MQTT 訊息
        payload = json.dumps({
            "temp": t,
            "hum": h,
            "dist": dist,
            "close_sec": close_sec,
            "alarm": alarm,
        })

        dist_text = f"{dist} 公分" if dist is not None else "讀取失敗"
        alarm_text = "【警報響起！】" if alarm else "正常"
        status_msg = f"目前距離: {dist_text} | 靠近秒數: {close_sec} 秒 | 狀態: {alarm_text}"

        try:
            if client is None:
                client = try_mqtt_connect()
            if client is not None:
                client.check_msg()
                client.publish(TOPIC_PUB, payload)
                print("[已連線] " + status_msg)
            else:
                print("[離線中] " + status_msg)
        except Exception:
            client = None
            print("[斷線中] " + status_msg)

        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
