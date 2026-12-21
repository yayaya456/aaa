import json
import time
import dht
import machine
from machine import Pin, PWM, time_pulse_us  # 【修改1】多匯入 PWM
import network
from umqtt.simple import MQTTClient
import ubinascii

STUDENT_ID = "D1515418"
WIFI_SSID = "Lunar Eclipse"
WIFI_PASS = "asdfghjkl"
MQTT_BROKER = "mqtt.clearsky.idv.tw"
MQTT_PORT = 1883
MQTT_USER = "aita"
MQTT_PASS = "AITAb109"

# 1. 硬體腳位設定
CLIENT_ID = b"esp32-" + ubinascii.hexlify(machine.unique_id())
TOPIC_PUB = (STUDENT_ID + "/aita/esp32/fridge/status").encode()
TOPIC_SUB = (STUDENT_ID + "/aita/esp32/fridge/cmd").encode()
INTERVAL = 1
CLOSE_DIST_CM = 20.0
ALERT_SECONDS = 6

TRIG = Pin(5, Pin.OUT)
ECHO = Pin(18, Pin.IN)
DHT_SENSOR = dht.DHT11(Pin(15))

# 【修改2】蜂鳴器改用 PWM 頻率驅動（2000Hz）
BUZZER = PWM(Pin(25), freq=2000)
BUZZER.duty(0)  # 開機設為 0（安靜）

close_sec = 0
is_muted = False

# 2. 不等待、不卡死的連線啟動
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(WIFI_SSID, WIFI_PASS)

def on_message(topic, msg):
    global is_muted
    if msg.decode().strip() == "mute_alarm":
        is_muted = True
        BUZZER.duty(0)  # 【修改3】遠端靜音時設為 0
        print("收到遠端靜音指令！")

def try_mqtt_connect():
    if not wlan.isconnected():
        return None
    try:
        c = MQTTClient(
            CLIENT_ID,
            MQTT_BROKER,
            port=MQTT_PORT,
            user=MQTT_USER.encode(),
            password=MQTT_PASS.encode(),
            keepalive=60,
        )
        c.set_callback(on_message)
        c.connect()
        c.subscribe(TOPIC_SUB)
        print("MQTT 連線成功！")
        return c
    except Exception:
        return None

def read_distance():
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
    global close_sec, is_muted
    client = try_mqtt_connect()

    while True:
        # 1. 讀取感測器
        t, h = None, None
        try:
            DHT_SENSOR.measure()
            t = DHT_SENSOR.temperature()
            h = DHT_SENSOR.humidity()
        except Exception:
            pass

        dist = read_distance()

        # 2. 判斷「太靠近」的秒數與蜂鳴器控制
        if dist is not None:
            if dist < CLOSE_DIST_CM:
                close_sec += INTERVAL
            else:
                close_sec = 0
                is_muted = False

        alarm = (close_sec >= ALERT_SECONDS) and (not is_muted)
        BUZZER.duty(30 if alarm else 0)  # 【修改4】警報響起給 512 頻率，平時給 0 安靜

        # 3. 嘗試收發 MQTT
        payload = json.dumps({"temp": t, "hum": h, "dist": dist, "close_sec": close_sec, "alarm": alarm})
        
        dist_text = str(dist) + " 公分" if dist is not None else "讀取失敗"
        alarm_text = "【警報響起！】" if alarm else "正常"
        status_msg = "目前距離: " + dist_text + " | 靠近秒數: " + str(close_sec) + " 秒 | 狀態: " + alarm_text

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


