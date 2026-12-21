import csv
import os
from datetime import datetime

def save_to_csv(filename: str, data: dict):
    """將接收到的 MQTT 感測器數據寫入 CSV 檔案"""
    file_exists = os.path.isfile(filename)
    fieldnames = ["timestamp", "temp", "humi", "dist", "close_sec", "alarm"]
    
    with open(filename, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        
        row = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "temp": data.get("temp", 0),
            "humi": data.get("humi", 0),
            "dist": data.get("dist", 0),
            "close_sec": data.get("close_sec", 0),
            "alarm": data.get("alarm", False)
        }
        writer.writerow(row)

def count_alarms_recursive(records: list) -> int:
    """使用遞迴計算歷史紀錄中觸發警報 (alarm=True) 的總次數"""
    if not records:
        return 0
    current = 1 if records[0].get("alarm") in (True, "True", "1") else 0
    return current + count_alarms_recursive(records[1:])

