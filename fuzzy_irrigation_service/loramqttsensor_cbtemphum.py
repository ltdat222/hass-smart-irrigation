import serial
import json
import time
import paho.mqtt.client as mqtt

ser = serial.Serial('COM4', 9600)
print("Đang lắng nghe dữ liệu từ COM4...")

mqttc = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqttc.username_pw_set("mqttuser", "mqtt123")
mqttc.connect("homeassistant", 1883, 60)
mqttc.loop_start()

device_id = "lora_temphum"
device_info = {
    "identifiers": [device_id],
    "name": "MQTT Cảm biến nhiệt độ và độ ẩm",
    "manufacturer": "Tdat",
    "model": "Lora thuan custom 1",
    "sw_version": "1.0"
}

mqttc.publish(f"homeassistant/sensor/{device_id}_temperature/config", json.dumps({
    "name": "Temperature Sensor",
    "state_topic": f"sensor/garden/{device_id}/data",
    "unit_of_measurement": "°C",
    "device_class": "temperature",
    "value_template": "{{ value_json.temperature }}",
    "unique_id": f"{device_id}_temperature_v2",
    "device": device_info
}), retain=True)

mqttc.publish(f"homeassistant/sensor/{device_id}_humidity/config", json.dumps({
    "name": "Humidity Sensor",
    "state_topic": f"sensor/garden/{device_id}/data",
    "unit_of_measurement": "%",
    "device_class": "humidity",
    "value_template": "{{ value_json.humidity }}",
    "unique_id": f"{device_id}_humidity_v2",
    "device": device_info
}), retain=True)

mqttc.publish(f"homeassistant/sensor/{device_id}_battery/config", json.dumps({
    "name": "Battery Sensor",
    "state_topic": f"sensor/garden/{device_id}/data",
    "unit_of_measurement": "%",
    "device_class": "battery",
    "value_template": "{{ value_json.battery }}",
    "unique_id": f"{device_id}_battery_v2",
    "device": device_info
}), retain=True)

print("Đã gửi config MQTT Discovery cho Home Assistant")

try:
    while True:
        line = ser.readline().decode(errors='ignore').strip()
        if not line:
            continue

        print(">>", line)
        try:
            data = json.loads(line)


            mqttc.publish(f"sensor/garden/{device_id}/data", json.dumps({
                "temperature": data.get("temperature"),
                "humidity": data.get("humidity"),
                "battery": data.get("battery", 100)
            }))
            print("Đã gửi lên MQTT.")

        except json.JSONDecodeError:
            print("Không phải dữ liệu JSON hợp lệ")

        time.sleep(1)

except KeyboardInterrupt:
    print("Đã dừng.")
    mqttc.loop_stop()
    mqttc.disconnect()
