# 宿舍冰箱防偷吃與智慧監控系統 (115-1 期末專題)

* **學號 / 姓名**：D1515418 黃文佑
* **專題目標**：透過 ESP32 搭配超音波感測器即時偵測冰箱周圍人員靠近時間，當異常停留超過警戒秒數時自動觸發蜂鳴器警報，並透過 MQTT 協定將狀態即時同步至電腦端 Python 程式與 Node-RED 儀表板，支援遠端一鍵靜音與歷史警報次數統計。

---

## 一、 系統架構與硬體接線

### 1. 硬體清單
* **微控制器**：ESP32 開發板（燒錄 MicroPython 韌體）
* **距離感測器**：HC-SR04 超音波測距模組
* **警報輸出**：蜂鳴器模組（PWM 控制音量）

### 2. ESP32 腳位接線表

| 感測器 / 模組 | 模組腳位 | ESP32 腳位 | 說明 |
| :--- | :--- | :--- | :--- |
| **HC-SR04 超音波** | VCC | 5V / VIN | 電源正極 |
| **HC-SR04 超音波** | GND | GND | 電源負極 |
| **HC-SR04 超音波** | TRIG | **GPIO 5** | 觸發發射超音波訊號 |
| **HC-SR04 超音波** | ECHO | **GPIO 18** | 接收超音波回波訊號 |
| **蜂鳴器 (Buzzer)** | I/O (+) | **GPIO 25** | PWM 警報音輸出（頻率 2000Hz） |
| **蜂鳴器 (Buzzer)** | GND (-) | GND | 電源負極 |

---

## 二、 專案資料夾結構

```text
115-1_FinalProject_D1515418_黃文佑/
├── .gitignore                 # 排除 .venv、__pycache__ 與真實帳密設定檔
├── pyproject.toml             # uv 專案套件設定檔（paho-mqtt）
├── uv.lock                    # uv 套件版本鎖定檔
├── README.md                  # 專案說明文件
├── data/                      # 自動生成的數據紀錄資料夾
│   └── fridge_log.csv         # 電腦端接收 MQTT 後寫入的歷史紀錄
├── docs/                      # 通訊規範文件
│   └── topics.md              # MQTT 主題與 JSON 資料格式說明
├── esp32/                     # ESP32 微控制器端程式碼
│   ├── main.py                # ESP32 主程式（測距、蜂鳴器控制與 MQTT 收發）
│   └── wifi_config.example.py # Wi-Fi 與 MQTT 設定範本
├── node-red/                  # Node-RED 儀表板流程檔
├── slides/                    # 期末專題簡報
├── video/                     # 專題操作演示影片
└── src/                       # 電腦端 Python 主程式（模組化拆分）
    ├── main.py                # 電腦端入口程式（MQTT 訂閱、互動控制、CLI 門檻設定）
    └── helper.py              # 輔助函式模組（CSV 讀寫、遞迴統計歷史警報次數）
```

---

## 三、 操作與執行步驟

### 步驟 1：設定與啟動 ESP32 端
1. 參考 `esp32/wifi_config.example.py` 建立 `esp32/wifi_config.py`（或直接在 `esp32/main.py` 填入 2.4GHz Wi-Fi 與 MQTT 帳密）。
2. 使用 Thonny 連接 ESP32，將 `esp32/main.py` 上傳並執行。
3. 運作邏輯：每 1 秒測距一次，當距離小於 **20.0 cm** 時開始累計靠近秒數；達到 **6 秒** 時啟動蜂鳴器警報，直到人員離開或收到遠端靜音指令為止。

### 步驟 2：啟動電腦端監控程式
1. 確認電腦已安裝 `uv`，於專案根目錄開啟終端機並同步套件環境：
   ```bash
   uv sync
   ```
2. 執行電腦端主程式：
   ```bash
   uv run src/main.py
   ```
3. 依照畫面提示輸入自訂的警戒秒數門檻（直接按 Enter 預設為 6 秒），程式即開始即時監聽 MQTT 狀態並自動寫入 `data/fridge_log.csv`。
4. **遠端控制**：當警報響起時，在終端機輸入 **`m`** 並按 Enter，即可發送 `mute_alarm` 指令遠端關閉 ESP32 蜂鳴器；輸入 **`q`** 可結束程式。