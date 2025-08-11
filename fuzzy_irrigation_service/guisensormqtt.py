import time
import json
import random
import paho.mqtt.client as mqtt

mqttc = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqttc.username_pw_set("mqttuser", "mqtt123")
mqttc.connect("homeassistant", 1883, 60)
mqttc.loop_start()

try:
    while True:
        payload = {
            "temperature": round(random.uniform(25, 35), 2),
            "moisture": round(random.uniform(30, 70), 2),
            "battery": random.randint(85, 100)
        }
        mqttc.publish("sensor/garden/device_1/data", json.dumps(payload))
        print("Đã gửi:", payload)
        time.sleep(10)

except KeyboardInterrupt:
    mqttc.loop_stop()
    mqttc.disconnect()
