import json
import os
import paho.mqtt.client as mqtt
import helper  # 匯入自己拆分的模組

# 連線參數（優先讀取環境變數，避免硬寫敏感密碼）
MQTT_BROKER = os.getenv("MQTT_BROKER", "mqtt.clearsky.idv.tw")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USER = os.getenv("MQTT_USER", "aita")
MQTT_PASS = os.getenv("MQTT_PASS", "")
TOPIC_SUB = "D1515418/aita/esp32/fridge/status"
CSV_FILE = "fridge_log.csv"

history_records = []
alert_threshold = 1


def get_cli_threshold() -> int:
    """透過 CLI 取得使用者設定的累計警報提醒門檻，並驗證輸入合法性"""
    while True:
        user_input = input("請輸入電腦端累計警報提醒門檻（正整數，預設 3）：").strip()
        if user_input == "":
            return 3
        if user_input.isdigit() and int(user_input) > 0:
            return int(user_input)
        print("輸入格式錯誤，請輸入大於 0 的整數！")


def on_connect(client, userdata, flags, rc, properties=None):
    """MQTT 連線成功回呼函式"""
    if rc == 0:
        print(f"[系統] 已連線至 MQTT Broker ({MQTT_BROKER})，訂閱主題：{TOPIC_SUB}")
        client.subscribe(TOPIC_SUB)
    else:
        print(f"[錯誤] MQTT 連線失敗，錯誤碼：{rc}")


def on_message(client, userdata, msg):
    """接收 ESP32 感測訊息，解析 JSON、儲存 CSV 並執行遞迴統計"""
    global history_records
    try:
        raw_text = msg.payload.decode("utf-8")
        payload = json.loads(raw_text)
    except Exception as e:
        print(f"[警告] 收到無效的 JSON 格式，已略過：{e}")
        return

    # 格式化輸出（含精度控制）
    temp = payload.get("temp")
    dist = payload.get("dist")
    temp_str = f"{temp:.1f}°C" if isinstance(temp, (int, float)) else "N/A"
    dist_str = f"{dist:.1f}cm" if isinstance(dist, (int, float)) else "N/A"
    print(f"收到資料 -> 溫度: {temp_str} | 距離: {dist_str} | 警報: {payload.get('alarm')}")

    # 1. 呼叫 helper 模組儲存 CSV
    helper.save_to_csv(CSV_FILE, payload)

    # 2. 更新歷史紀錄並限制最大長度（避免超過 Python 遞迴深度上限）
    history_records.append(payload)
    if len(history_records) > 200:
        history_records = history_records[-200:]

    # 3. 呼叫 helper 模組進行遞迴統計
    total_alarms = helper.count_alarms_recursive(history_records)
    print(f"目前近 200 筆累計警報次數：{total_alarms} 次")
    if total_alarms >= alert_threshold:
        print(f"【注意】累計警報已達設定門檻（{alert_threshold} 次）！")


def main():
    """PC 端主程式進入點"""
    global alert_threshold
    alert_threshold = get_cli_threshold()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if MQTT_USER:
        client.username_pw_set(MQTT_USER, MQTT_PASS)

    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
        client.loop_forever()
    except KeyboardInterrupt:
        print("\n[系統] 使用者手動停止監控程式。")
    except Exception as e:
        print(f"[錯誤] 網路連線發生異常：{e}")


if __name__ == "__main__":
    main()
