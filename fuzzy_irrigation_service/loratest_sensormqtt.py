import paho.mqtt.publish as publish
import json
#Test
payload = {
    "temperature": 24.6,
    "humidity": 65.2,
    "battery": 100,
    "moisture": 48.3
}

publish.single(
    "sensor/garden/device_1/data",
    json.dumps(payload),
    hostname="homeassistant",
    port=1883,
    auth={"username": "mqttuser", "password": "mqtt123"}
)
