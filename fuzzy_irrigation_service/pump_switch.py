import paho.mqtt.client as mqtt

BROKER = "homeassistant"
USERNAME = "mqttuser"
PASSWORD = "mqtt123"

COMMAND_TOPIC = "garden/pump/set"
STATE_TOPIC = "garden/pump/state"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Đã kết nối MQTT thành công.")
        print("Truy cập thành công vào hệ thống Home Assistant thông qua broker.")
        client.subscribe(COMMAND_TOPIC)
    else:
        print("Kết nối MQTT thất bại. Mã lỗi:", rc)

def on_message(client, userdata, msg):
    message = msg.payload.decode()
    print("Nhận lệnh:", message)
    if message == "ON":
        print("Máy bơm đang bật")
        client.publish(STATE_TOPIC, "ON")
    elif message == "OFF":
        print("Máy bơm đã tắt")
        client.publish(STATE_TOPIC, "OFF")

client = mqtt.Client()
client.username_pw_set(USERNAME, PASSWORD)
client.on_connect = on_connect
client.on_message = on_message

try:
    client.connect(BROKER, 1883, 60)
    client.loop_forever()
except KeyboardInterrupt:
    print("Đã dừng gửi dữ liệu công tắc.")
    client.disconnect()
    client.loop_stop()
except Exception as e:
    print("Không thể kết nối đến MQTT broker. Lỗi:", e)
