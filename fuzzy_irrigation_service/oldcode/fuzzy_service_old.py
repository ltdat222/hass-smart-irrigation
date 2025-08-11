import time
import json
import numpy as np
import paho.mqtt.client as mqtt
import skfuzzy as fuzz

# ========== MQTT Configuration ==========
MQTT_BROKER = "192.168.1.124"       # ⚠️ Đổi thành IP của Home Assistant (nơi chạy Mosquitto broker)
MQTT_PORT = 1883
MQTT_USER = "fuzzy_mqtt"            # ⚠️ Thay bằng username bạn đã tạo trong Home Assistant
MQTT_PASS = "fuzzy123"              # ⚠️ Thay bằng password tương ứng

MQTT_TOPIC_SUB = "home/soil_data"          # Topic nhận dữ liệu moisture + temperature
MQTT_TOPIC_PUB = "home/irrigation_level"   # Topic gửi kết quả fuzzy tưới cây

# ========== Fuzzy Calculation ==========
def calculate_irrigation(moisture, temperature):
    # Membership functions for moisture
    x = np.arange(0, 101, 1)
    dry = fuzz.trimf(x, [0, 0, 40])
    moist = fuzz.trimf(x, [30, 50, 70])
    wet = fuzz.trimf(x, [60, 100, 100])

    dry_level = fuzz.interp_membership(x, dry, moisture)
    moist_level = fuzz.interp_membership(x, moist, moisture)
    wet_level = fuzz.interp_membership(x, wet, moisture)

    # Simple fuzzy rule
    if dry_level > 0.6:
        return "high"
    elif moist_level > 0.6:
        return "medium"
    else:
        return "low"

# ========== MQTT Events ==========
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ Connected to MQTT broker successfully")
        client.subscribe(MQTT_TOPIC_SUB)
    else:
        print(f"❌ Failed to connect. Return code={rc}")

def on_disconnect(client, userdata, rc):
    print(f"❌ Disconnected from MQTT broker (rc={rc})")

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())
        moisture = float(data.get("moisture", 0))
        temperature = float(data.get("temperature", 0))

        result = calculate_irrigation(moisture, temperature)
        client.publish(MQTT_TOPIC_PUB, result)
        print(f"📥 Moisture={moisture} | Temp={temperature} → 🚿 Irrigation={result}")
    except Exception as e:
        print(f"[ERROR] on_message: {e}")

# ========== Main MQTT Client ==========
client = mqtt.Client()
client.username_pw_set(MQTT_USER, MQTT_PASS)
client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.on_message = on_message

client.connect(MQTT_BROKER, MQTT_PORT, 60)
client.loop_forever()
