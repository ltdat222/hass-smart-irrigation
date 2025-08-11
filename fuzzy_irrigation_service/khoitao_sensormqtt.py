import json
import paho.mqtt.client as mqtt
#cái gốc
mqttc = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqttc.username_pw_set("mqttuser", "mqtt123")
mqttc.connect("homeassistant", 1883, 60)
mqttc.loop_start()

# Thông tin thiết bị chung
device_info = {
    "identifiers": ["device_1"],
    "name": "Garden Sensor Node",
    "manufacturer": "FuzzyIrrigationSystem",
    "model": "DHT11-MQTT-v1",
    "sw_version": "1.0"
}

# 1. Cảm biến nhiệt độ
mqttc.publish("homeassistant/sensor/temp_1/config", json.dumps({
    "name": "Temperature Sensor",
    "state_topic": "sensor/garden/device_1/data",
    "unit_of_measurement": "°C",
    "device_class": "temperature",
    "value_template": "{{ value_json.temperature }}",
    "unique_id": "sensor_temp_1",
    "device": device_info
}), retain=True)

# 2. Cảm biến độ ẩm đất
mqttc.publish("homeassistant/sensor/moisture_1/config", json.dumps({
    "name": "Soil Moisture Sensor",
    "state_topic": "sensor/garden/device_1/data",
    "unit_of_measurement": "%",
    "device_class": "humidity",
    "value_template": "{{ value_json.moisture }}",
    "unique_id": "sensor_moisture_1",
    "device": device_info
}), retain=True)

# 3. Cảm biến pin
mqttc.publish("homeassistant/sensor/battery_1/config", json.dumps({
    "name": "Battery Sensor",
    "state_topic": "sensor/garden/device_1/data",
    "unit_of_measurement": "%",
    "device_class": "battery",
    "value_template": "{{ value_json.battery }}",
    "unique_id": "sensor_battery_1",
    "device": device_info
}), retain=True)

mqttc.loop_stop()
mqttc.disconnect()
