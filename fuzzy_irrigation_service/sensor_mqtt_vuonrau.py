import paho.mqtt.client as mqtt
import time
import json
import random

BROKER = "homeassistant" #change for suit for your broker
USERNAME = ""
PASSWORD = ""

TOPIC = "sensor/garden/data"

client = mqtt.Client()
client.username_pw_set(USERNAME, PASSWORD)

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Đã kết nối MQTT - sẵn sàng gửi dữ liệu cảm biến.")
    else:
        print("Kết nối thất bại, mã lỗi:", rc)

client.on_connect = on_connect

try:
    client.connect(BROKER, 1883, 60)
    client.loop_start()

    while True:
        moisture = round(random.uniform(20, 70), 2)
        temperature = round(random.uniform(20, 35), 2)
        battery = 100

        data = {
            "moisture": moisture,
            "temperature": temperature,
            "battery": battery
        }

        json_payload = json.dumps(data)
        client.publish(TOPIC, json_payload)
        print("Đã gửi:", json_payload)

        time.sleep(20)

except KeyboardInterrupt:
    print("Đã dừng gửi dữ liệu cảm biến.")
    client.disconnect()
    client.loop_stop()
except Exception as e:
    print("Lỗi khi chạy script:", e)

