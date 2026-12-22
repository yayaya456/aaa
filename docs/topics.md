# MQTT Topic 與資料規格說明文件

本文件說明「宿舍共用冰箱異常開啟與溫濕度監測系統」所使用之 MQTT 通訊架構、Topic 命名規則、Payload 格式與連線品質設定。

## 1. Broker 連線資訊
* **Broker 位址**：`mqtt.clearsky.idv.tw`
* **通訊埠號**：`1883`（TCP）
* **Client ID 命名規則**：
  * ESP32 端：`esp32_fridge_D1515418`
  * PC Python 紀錄端：`pc_monitor_D1515418`
  * Node-RED 儀表板：`nodered_fridge_D1515418`

---

## 2. Topic 總覽表

| Topic 名稱 | 發布端 (Publisher) | 訂閱端 (Subscriber) | QoS | Retain | 用途說明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `D1515418/aita/esp32/fridge/status` | ESP32 感測節點 | Node-RED 儀表板、<br>PC Python 紀錄程式 | 1 | `false` | 每 1 秒定時上報冰箱距離、溫濕度、靠近秒數與警報狀態 |
| `D1515418/aita/esp32/fridge/cmd` | Node-RED 儀表板 | ESP32 感測節點 | 1 | `false` | 遠端下發蜂鳴器靜音控制指令 |

---

## 3. Payload 資料格式規格

### 3.1 狀態上報：`D1515418/aita/esp32/fridge/status`
* **傳輸格式**：JSON 字串
* **發送頻率**：每 1 秒發送一次
* **範例資料**：
```json
{
  "temp": 24.5,
  "hum": 60.0,
  "dist": 12.3,
  "close_sec": 6,
  "alarm": true
}
```
* **欄位定義**：
  * `temp` (float)：DHT11 感測器量測之溫度數值（單位：°C）。若感測器讀取失敗則回傳 `null` 或前次有效值。
  * `hum` (float)：DHT11 感測器量測之相對濕度（單位：%）。
  * `dist` (float)：HC-SR04 超音波感測器量測之物體距離（單位：cm）。
  * `close_sec` (int)：偵測到有人靠近或開門（距離小於警戒門檻）的連續累計秒數；當距離恢復正常時歸零。
  * `alarm` (bool)：目前是否處於異常警報狀態（`true` 代表觸發蜂鳴器警報，`false` 代表正常或已遠端靜音）。

### 3.2 遠端控制：`D1515418/aita/esp32/fridge/cmd`
* **傳輸格式**：純文字字串（Plain Text）
* **可用指令與動作**：
  * `mute_alarm`：解除當前警報並將蜂鳴器靜音（當感測距離恢復安全範圍並重新觸發時，系統會自動重置靜音狀態）。

---

## 4. QoS 與 Retain 策略說明
1. **QoS 等級選擇（QoS 1）**：
   * 感測數據上報與遠端靜音指令皆採用 **QoS 1（At least once）**，確保關鍵的異常警報與靜音指令在宿舍無線網路不穩定時，至少能成功送達 Broker 一次，避免漏報或按了靜音卻沒反應。
2. **Retain 保留訊息設定（`false`）**：
   * 狀態上報與控制指令皆將 **Retain 設為 `false`**。特別是控制指令不啟用 Retain，可防止舊的 `mute_alarm` 訊息殘留在 Broker 上，避免 ESP32 重新開機或斷線重連時自動套用舊指令而導致警報失效。
