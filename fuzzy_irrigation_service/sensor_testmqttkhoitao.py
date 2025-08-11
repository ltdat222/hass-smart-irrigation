import logging
import paho.mqtt.client as mqtt
import json

logging.basicConfig(level=logging.DEBUG)

mqttc = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqttc.enable_logger()

mqttc.username_pw_set("", "") #account and password here
mqttc.connect("homeassistant", 1883, 60)
mqttc.loop_start()

# Payload config cũ
config_payload = {
    "name": "Temperature Sensor N",
    "state_topic": "sensor/garden/device_n/data",
    "unit_of_measurement": "°C",
    "value_template": "{{ value_json.temperature }}",
    "device_class": "temperature",
    "unique_id": "sensor_temp_1"
}

mqttc.publish("homeassistant/sensor/temp_1/config", payload="null", retain=True)
#payload=json.dumps(config_payload)
mqttc.loop_stop()
mqttc.disconnect()

