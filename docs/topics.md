# MQTT 通訊主題與資料格式規範

## 一、 MQTT 伺服器連線資訊
* **Broker 位址**：`mqtt.clearsky.idv.tw`
* **通訊埠 (Port)**：`1883`
* **QoS 等級**：`0`（非保留訊息 Retain = False）
* **Client ID 命名規則**：
  * ESP32 端：`D1515418`（須與 Topic 前綴一致）
  * 電腦端 Python：`D1515418_PC`（區隔 ID 避免互相踢下線）

---

## 二、 主題 (Topic) 列表

| 方向 | 主題名稱 (Topic) | 發佈者 | 訂閱者 | 用途說明 |
| :--- | :--- | :--- | :--- | :--- |
| **上行 (狀態回報)** | `D1515418/aita/esp32/fridge/status` | ESP32 | 電腦端 Python、Node-RED | 每秒發佈最新超音波距離、靠近秒數與警報狀態 |
| **下行 (遠端控制)** | `D1515418/aita/esp32/fridge/cmd` | 電腦端 Python、Node-RED | ESP32 | 發送遠端解除警報（靜音）指令 |

---

## 三、 資料格式 (Payload) 定義

### 1. 狀態回報 (`D1515418/aita/esp32/fridge/status`)
採用標準 **JSON** 字串格式傳輸：

```json
{
  "dist": 14.5,
  "close_sec": 6,
  "alarm": true
}
```

#### 欄位說明

| 欄位鍵值 | 資料型態 | 單位 / 範圍 | 說明 |
| :--- | :--- | :--- | :--- |
| `dist` | `float` 或 `null` | 公分 (cm) | 超音波感測器量測之距離；若感測超時或讀取失敗則為 `null` |
| `close_sec` | `int` | 秒 (s) | 距離連續小於警戒距離（20.0 cm）的累計秒數；人員離開後歸零 |
| `alarm` | `boolean` | `true` / `false` | 目前蜂鳴器是否處於警報觸發狀態（靠近達 6 秒且未被靜音時為 `true`） |

---

### 2. 遠端控制指令 (`D1515418/aita/esp32/fridge/cmd`)
採用純文字字串（Plain Text）傳輸：

| 指令字串 | 觸發條件 | ESP32 執行動作 |
| :--- | :--- | :--- |
| `mute_alarm` | 電腦端輸入 `m` 或點擊 Node-RED 靜音按鈕 | 立即將 `is_muted` 設為 `True`，並將蜂鳴器 PWM duty 歸零（關閉警報聲），直到人員離開感測範圍後重置 |
