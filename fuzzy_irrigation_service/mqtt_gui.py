import json
import paho.mqtt.client as mqtt
from fuzzy_logic import compute_irrigation

# ========== MQTT CONFIG ==========
MQTT_BROKER = "192.168.1.124"
MQTT_PORT = 1883
MQTT_USER = "fuzzy_mqtt"
MQTT_PASS = "fuzzy123"

MQTT_TOPIC_SUB = "home/soil_data"
MQTT_TOPIC_PUB = "home/irrigation_level"

# ========== MQTT CALLBACK ==========
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ MQTT Connected successfully")
        client.subscribe(MQTT_TOPIC_SUB)
        print(f"📡 Subscribed to topic: {MQTT_TOPIC_SUB}")
    else:
        print(f"❌ Connection failed with code {rc}")

def on_disconnect(client, userdata, rc):
    print(f"🔌 Disconnected from MQTT broker (rc={rc})")

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())
        moisture = float(data.get("moisture", 0))
        temperature = float(data.get("temperature", 0))

        irrigation_level = compute_irrigation(moisture, temperature)
        irrigation_level = round(irrigation_level, 2)

        client.publish(MQTT_TOPIC_PUB, irrigation_level)
        print(f"📥 Moisture={moisture} | Temp={temperature} → 🚿 Irrigation={irrigation_level}%")

    except Exception as e:
        print(f"[ERROR] on_message: {e}")

# ========== RUN MAIN CLIENT ==========
client = mqtt.Client(protocol=mqtt.MQTTv311)
client.username_pw_set(MQTT_USER, MQTT_PASS)
client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.on_message = on_message

client.connect(MQTT_BROKER, MQTT_PORT, 60)
client.loop_forever()
