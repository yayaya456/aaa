import csv
import os
from datetime import datetime


def save_to_csv(filename: str, data: dict) -> bool:
    """將接收到的 MQTT 感測器數據寫入 CSV 檔案，並具備例外防護機制"""
    try:
        file_exists = os.path.isfile(filename)
        fieldnames = ["timestamp", "dist", "close_sec", "alarm"]

        with open(filename, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()

            row = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "dist": data.get("dist", None),
                "close_sec": data.get("close_sec", 0),
                "alarm": data.get("alarm", False),
            }
            writer.writerow(row)
        return True
    except (OSError, csv.Error, TypeError, ValueError) as e:
        print(f"[錯誤] 寫入 CSV 檔案失敗：{e}")
        return False


def count_alarms_recursive(records: list) -> int:
    """使用遞迴計算歷史紀錄中觸發警報 (alarm=True) 的總次數"""
    if not records:
        return 0
    current = 1 if records[0].get("alarm") in (True, "True", "1", 1) else 0
    return current + count_alarms_recursive(records[1:])


if __name__ == "__main__":
    sample_data = [
        {"dist": 30.0, "close_sec": 0, "alarm": False},
        {"dist": 12.5, "close_sec": 6, "alarm": True},
        {"dist": 10.0, "close_sec": 7, "alarm": True},
    ]
    assert count_alarms_recursive(sample_data) == 2
    print("helper.py 遞迴測試通過！累計警報次數：", count_alarms_recursive(sample_data))
