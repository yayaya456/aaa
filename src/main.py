import csv
import json
import os
import sys
import threading
import paho.mqtt.client as mqtt

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from helper import save_to_csv, count_alarms_recursive

BROKER = "mqtt.clearsky.idv.tw"
PORT = 1883
USER = "aita"
PASS = "AITAb109"
CLIENT_ID = "D1515418_PC"

TOPIC_SUB = "D1515418/aita/esp32/fridge/status"
TOPIC_PUB = "D1515418/aita/esp32/fridge/cmd"
CSV_FILE = "data/fridge_log.csv"

local_alert_threshold = 6


def load_records(filename: str) -> list:
    """讀取歷史 CSV 紀錄，供 helper.py 的遞迴函式統計警報次數"""
    if not os.path.isfile(filename):
        return []
    try:
        with open(filename, mode="r", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except Exception as e:
        print(f"[警告] 讀取歷史紀錄失敗：{e}")
        return []


def on_connect(client, userdata, flags, reason_code, properties=None):
    """MQTT 連線成功後自動訂閱 ESP32 狀態主題"""
    if reason_code == 0:
        print(f"\n[連線成功] 已連上 {BROKER}，正在監聽：{TOPIC_SUB}")
        print("💡 操作提示：輸入 'm' 並按 Enter 可遠端解除 ESP32 警報；輸入 'q' 離開程式\n")
        client.subscribe(TOPIC_SUB)
    else:
        print(f"[連線失敗] 錯誤代碼：{reason_code}")


def on_message(client, userdata, msg):
    """收到 ESP32 傳來的感測器 JSON 數據時觸發"""
    try:
        payload = msg.payload.decode("utf-8")
        data = json.loads(payload)

        # 1. 寫入 CSV 紀錄檔
        os.makedirs(os.path.dirname(CSV_FILE), exist_ok=True)
        save_to_csv(CSV_FILE, data)

        # 2. 遞迴統計歷史警報次數
        records = load_records(CSV_FILE)
        total_alarms = count_alarms_recursive(records)

        # 3. 解析距離與警報欄位（dist, close_sec, alarm）
        dist = data.get("dist", "N/A")
        close_sec = data.get("close_sec", 0)
        esp_alarm = data.get("alarm", False)

        is_alert = esp_alarm or (isinstance(close_sec, (int, float)) and close_sec >= local_alert_threshold)
        status_text = "🚨 【警報響起！有人靠近冰箱】" if is_alert else "正常"

        print(
            f"距離: {dist} cm | 靠近秒數: {close_sec}s | "
            f"狀態: {status_text} (歷史累計警報: {total_alarms} 次)"
        )
    except json.JSONDecodeError:
        print(f"[錯誤] 收到非 JSON 格式的訊息：{msg.payload}")
    except Exception as e:
        print(f"[錯誤] 處理訊息時發生異常：{e}")


def command_listener(client: mqtt.Client):
    """背景執行緒：接收鍵盤指令，實現電腦端遠端控制 ESP32"""
    while True:
        try:
            cmd = input().strip().lower()
            if cmd == "m":
                client.publish(TOPIC_PUB, "mute_alarm")
                print(">>> [遠端控制] 已發送 'mute_alarm' 指令給 ESP32！")
            elif cmd == "q":
                print(">>> [系統] 正在關閉監控程式...")
                client.disconnect()
                os._exit(0)
        except EOFError:
            break


def main():
    global local_alert_threshold

    print("=== 宿舍冰箱防偷吃監控系統 (電腦端) ===")
    user_input = input("請設定警戒秒數門檻 (直接按 Enter 預設為 6 秒)：").strip()
    if user_input.isdigit() and int(user_input) > 0:
        local_alert_threshold = int(user_input)
    print(f"[設定] 目前警戒秒數門檻為：{local_alert_threshold} 秒")

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=CLIENT_ID)
    client.username_pw_set(USER, PASS)
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        print("正在連線至 MQTT Broker...")
        client.connect(BROKER, PORT, keepalive=60)
        threading.Thread(target=command_listener, args=(client,), daemon=True).start()
        client.loop_forever()
    except KeyboardInterrupt:
        print("\n[系統] 使用者手動停止監控程式。")
        client.disconnect()
    except Exception as e:
        print(f"[錯誤] 無法連線至 MQTT 伺服器：{e}")


if __name__ == "__main__":
    main()
