import serial
import json
import time
import paho.mqtt.client as mqtt

# Cấu hình Serial (nhận từ LoRa USB)
ser = serial.Serial('COM4', 9600)
print("Đang lắng nghe dữ liệu từ COM4...")

# Cấu hình kết nối MQTT
mqttc = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqttc.username_pw_set("mqttuser", "mqtt123")
mqttc.connect("homeassistant", 1883, 60)
mqttc.loop_start()

# Thông tin thiết bị
device_id = "soilmoisture_lora_01"
device_info = {
    "identifiers": [device_id],
    "name": "Cảm biến độ ẩm đất qua LoRa",
    "manufacturer": "TDAT",
    "model": "Lora thuan custom 2",
    "sw_version": "2.0"
}

# MQTT Discovery cho Soil Moisture
mqttc.publish(f"homeassistant/sensor/{device_id}_moisture/config", json.dumps({
    "name": "Soil Moisture",
    "state_topic": f"sensor/garden/{device_id}/data",
    "unit_of_measurement": "%",
    "device_class": "moisture",
    "value_template": "{{ value_json.moisture }}",
    "unique_id": f"{device_id}_moisture_cbdoamv1",
    "device": device_info
}), retain=True)

# MQTT Discovery cho Battery (đã sửa unique_id để tránh cache cũ)
mqttc.publish(f"homeassistant/sensor/{device_id}_battery/config", json.dumps({
    "name": "Battery Level",
    "state_topic": f"sensor/garden/{device_id}/data",
    "unit_of_measurement": "%",
    "device_class": "battery",
    "value_template": "{{ value_json.battery }}",
    "unique_id": f"{device_id}_battery_cbdoamv1",
    "device": device_info
}), retain=True)

print("Đã gửi config MQTT Discovery cho Home Assistant")

# Nhận dữ liệu từ LoRa và gửi lên MQTT
try:
    while True:
        line = ser.readline().decode(errors='ignore').strip()
        if not line:
            continue

        print(">>", line)
        try:
            data = json.loads(line)

            mqttc.publish(f"sensor/garden/{device_id}/data", json.dumps({
                "moisture": data.get("moisture"),
                "battery": data.get("battery", 100)
            }))
            print(f"Đã gửi moisture={data.get('moisture')}%, battery={data.get('battery')}% lên MQTT")

        except json.JSONDecodeError:
            print("⚠️ Dữ liệu không phải JSON hợp lệ")

        time.sleep(1)

except KeyboardInterrupt:
    print("Dừng chương trình.")
    mqttc.loop_stop()
    mqttc.disconnect()
