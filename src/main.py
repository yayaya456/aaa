import json
import paho.mqtt.client as mqtt
import helper  # 匯入自己拆分的模組

# ... (略過 MQTT 設定與連線程式碼) ...

history_records = []

def on_message(client, userdata, msg):
    payload = json.loads(msg.payload.decode("utf-8"))
    print("收到資料:", payload)
    
    # 1. 呼叫 helper 模組儲存 CSV
    helper.save_to_csv("fridge_log.csv", payload)
    
    # 2. 呼叫 helper 模組進行遞迴統計
    history_records.append(payload)
    total_alarms = helper.count_alarms_recursive(history_records)
    print(f"目前累計警報次數: {total_alarms}")

