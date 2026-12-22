### 接線表

| 元件名稱 | 元件腳位 | ESP32 腳位 | 工作電壓 | 備註 |
| :--- | :--- | :--- | :--- | :--- |
| **HC-SR04 超音波** | VCC / GND | 5V (VIN) / GND | 5V | 偵測靠近與開門距離 |
| **HC-SR04 超音波** | TRIG / ECHO | GPIO 5 / GPIO 18 | 3.3V~5V | 距離小於門檻觸發警報 |
| **DHT11 溫濕度** | VCC / GND | 3.3V / GND | 3.3V | 監測環境/內部溫濕度 |
| **DHT11 溫濕度** | DATA | GPIO 15 | 3.3V | 數位訊號輸出 |
| **主動式蜂鳴器** | I/O (+) / GND (-) | GPIO 25 / GND | 3.3V | PWM 驅動現場聲響警示 |

---

## 4. MQTT Topic 規劃表

| Topic | 方向 | Payload 範例 | QoS | Retain | 說明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `D1515418/aita/esp32/fridge/status` | ESP32 → Broker | `{"temp": 24.5, "hum": 60.0, "dist": 12.3, "close_sec": 6, "alarm": true}` | 1 | 否 | 每 1 秒定時上報感測數據、靠近秒數與警報狀態 |
| `D1515418/aita/esp32/fridge/cmd` | Dashboard → ESP32 | `mute_alarm` | 1 | 否 | 遠端控制蜂鳴器靜音（目標離開後自動重置） |

* **QoS 與 Retain 選擇理由**：上報與控制皆採用 **QoS 1**，確保警報與靜音指令至少送達一次；控制指令關閉 **Retain**（設為否），避免舊的靜音指令殘留在 Broker 導致下次開機或重新連線時誤觸靜音。
* **失效處理**：當 Wi-Fi 斷線、Broker 連線失敗或感測器讀取回傳 `None` / 異常值時，程式透過 `try/except` 捕捉例外並切換為離線警報模式、在背景自動重連，確保現場防盜警示持續運作不當機。

---

## 5. 安裝與執行步驟

### 步驟一：啟動電腦端 Python 監控與紀錄程式
1. 進入專案根目錄並同步 `uv` 虛擬環境：
   ```bash
   uv sync
   ```
2. 執行主程式（支援 CLI 互動輸入警報門檻與查看遞迴統計結果）：
   ```bash
   uv run src/main.py
   ```

### 步驟二：設定 ESP32 端程式
1. 開啟 `esp32/main.py`，於程式上方填入 Wi-Fi 名稱、密碼與 MQTT Broker 連線資訊（格式可參考 `esp32/wifi_config.example.py`）。
2. 使用 Thonny 將 `esp32/main.py` 上傳至 ESP32 開發板並執行。

### 步驟三：啟動 Node-RED 儀表板
1. 啟動本地端 Node-RED（預設埠號 `1880`）。
2. 點選右上角選單「匯入 (Import)」，選擇 `node-red/flow.json`，填入 MQTT Broker 帳號密碼並點擊「部署 (Deploy)」。
3. 開啟 `http://127.0.0` 即可檢視即時圖表與操作遠端靜音按鈕。
