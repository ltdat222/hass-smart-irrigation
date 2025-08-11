import time
import json
import paho.mqtt.client as mqtt
import random

mqttc = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqttc.username_pw_set("", "") #account and password
mqttc.connect("homeassistant", 1883, 60)
mqttc.loop_start()

try:
    while True:
        # Dữ liệu thực ngẫu nhiên
        temperature = round(random.uniform(24, 32), 2)
        moisture = round(random.uniform(30, 70), 2)
        battery = random.randint(80, 100)

        payload = {
            "temperature": temperature,
            "moisture": moisture,
            "battery": battery
        }

        mqttc.publish("sensor/garden/device_1/data", json.dumps(payload))
        print("Đã gửi:", payload)

        time.sleep(10)  # Gửi mỗi 10 giây

except KeyboardInterrupt:
    mqttc.loop_stop()
    mqttc.disconnect()
    print("Ngắt kết nối MQTT.")

