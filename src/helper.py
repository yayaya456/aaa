import csv
import os
from datetime import datetime


def save_to_csv(filename: str, data: dict) -> bool:
    """將接收到的 MQTT 感測器數據寫入 CSV 檔案，並具備例外防護機制"""
    try:
        file_exists = os.path.isfile(filename)
        fieldnames = ["timestamp", "temp", "hum", "dist", "close_sec", "alarm"]

        with open(filename, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()

            row = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "temp": data.get("temp", None),
                "hum": data.get("hum", None),
                "dist": data.get("dist", None),
                "close_sec": data.get("close_sec", 0),
                "alarm": data.get("alarm", False),
            }
            writer.writerow(row)
        return True
    except Exception as e:
        print(f"[錯誤] 寫入 CSV 檔案失敗：{e}")
        return False


def count_alarms_recursive(records: list) -> int:
    """使用遞迴計算歷史紀錄中觸發警報 (alarm=True) 的總次數"""
    # 終止條件：當串列為空時回傳 0
    if not records:
        return 0
    current = 1 if records[0].get("alarm") in (True, "True", "1", 1) else 0
    return current + count_alarms_recursive(records[1:])


if __name__ == "__main__":
    # 模組獨立測試（對拍驗證）
    sample_data = [
        {"temp": 25.0, "hum": 60, "dist": 30.0, "close_sec": 0, "alarm": False},
        {"temp": 25.1, "hum": 61, "dist": 12.5, "close_sec": 6, "alarm": True},
        {"temp": 25.2, "hum": 60, "dist": 10.0, "close_sec": 7, "alarm": True},
    ]
    assert count_alarms_recursive(sample_data) == 2
    print("helper.py 遞迴測試通過！累計警報次數：", count_alarms_recursive(sample_data))