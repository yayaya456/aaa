# wifi_config.py - 專供 ESP32 讀取的設定檔

WIFI_SSID = "Lunar Eclipse"
WIFI_PASS = "asdfghjkl"

MQTT_BROKER = "mqtt.clearsky.idv.tw"
MQTT_PORT = 1883
MQTT_USER = "aita"
MQTT_PASS = "AITAb109"

STUDENT_ID = "D1515418"
CLIENT_ID = "esp32_fridge_D1515418"

# 發布與訂閱主題（若老師伺服器限制前綴，可將下方兩行註解取消並替換）
TOPIC_PUB = b"D1515418/aita/esp32/fridge/status"
TOPIC_SUB = b"D1515418/aita/esp32/fridge/cmd"

# 備用主題格式（若上方在 MQTT Explorer 沒看到，請改用這兩行）：
# TOPIC_PUB = b"course/115-1/D1515418/fridge/status"
# TOPIC_SUB = b"course/115-1/D1515418/fridge/cmd"