import time
import json
import logging
import requests
import yaml
import cv2
import numpy as np
import paho.mqtt.client as mqtt

from pathlib import Path
from datetime import datetime

from vision import analyze

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s"
)

with open("/app/config.yaml") as f:
    config = yaml.safe_load(f)

camera = config["camera"]
mqtt_cfg = config["mqtt"]

data_dir = Path("/data")
data_dir.mkdir(exist_ok=True)

root_topic = mqtt_cfg["topic"].rsplit("/", 1)[0]
pressure_topic = mqtt_cfg["topic"]
angle_topic = f"{root_topic}/angle"
status_topic = f"{root_topic}/status"
time_topic = f"{root_topic}/last_update"
availability_topic = f"{root_topic}/availability"

def publish(topic, payload, retain=True):
    if not mqtt_client.is_connected():
        logging.warning("MQTT disconnected, skipped: %s", topic)
        return

    info = mqtt_client.publish(
        topic, str(payload), qos=1, retain=retain
    )

    if info.rc != mqtt.MQTT_ERR_SUCCESS:
        logging.warning("MQTT publish failed: %s, rc=%s", topic, info.rc)

def publish_discovery(client):
    device = {
        "identifiers": ["gauge_reader"],
        "name": "Gauge Reader",
        "manufacturer": "ESP32-CAM",
        "model": "Analog pressure gauge reader"
    }

    sensors = [
        {
            "component": "sensor",
            "object_id": "pressure",
            "name": "Pressure",
            "state_topic": pressure_topic,
            "unit_of_measurement": "bar",
            "device_class": "pressure",
            "state_class": "measurement",
            "suggested_display_precision": 2
        },
        {
            "component": "sensor",
            "object_id": "angle",
            "name": "Needle angle",
            "state_topic": angle_topic,
            "unit_of_measurement": "°",
            "state_class": "measurement"
        },
        {
            "component": "sensor",
            "object_id": "last_update",
            "name": "Last measurement",
            "state_topic": time_topic,
            "device_class": "timestamp"
        },
        {
            "component": "sensor",
            "object_id": "status",
            "name": "Recognition status",
            "state_topic": status_topic,
            "entity_category": "diagnostic"
        }
    ]

    for sensor in sensors:
        component = sensor.pop("component")
        object_id = sensor.pop("object_id")

        payload = {
            **sensor,
            "unique_id": f"gauge_reader_{object_id}",
            "availability_topic": availability_topic,
            "payload_available": "online",
            "payload_not_available": "offline",
            "device": device
        }

        discovery_topic = (
            f"{mqtt_cfg['discovery_prefix']}/"
            f"{component}/gauge_reader_{object_id}/config"
        )

        client.publish(
            discovery_topic,
            json.dumps(payload),
            qos=1,
            retain=True
        )

    logging.info("Home Assistant MQTT Discovery published")

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        logging.info(
            "MQTT connected: %s:%s",
            mqtt_cfg["host"], mqtt_cfg["port"]
        )
        publish(availability_topic, "online")
        publish_discovery(client)
    else:
        logging.error("MQTT connection refused, code: %s", rc)

mqtt_client = mqtt.Client(client_id="gauge-reader-ha")
mqtt_client.username_pw_set(
    mqtt_cfg["username"],
    mqtt_cfg["password"]
)
mqtt_client.will_set(
    availability_topic, "offline", qos=1, retain=True
)
mqtt_client.on_connect = on_connect
mqtt_client.reconnect_delay_set(min_delay=2, max_delay=30)

mqtt_client.connect_async(
    mqtt_cfg["host"],
    int(mqtt_cfg["port"]),
    keepalive=60
)
mqtt_client.loop_start()

logging.info("Gauge Reader started")
logging.info("Camera: %s", camera["url"])
logging.info(
    "MQTT broker: %s:%s",
    mqtt_cfg["host"], mqtt_cfg["port"]
)

while True:
    try:
        response = requests.get(
            camera["url"],
            timeout=camera["timeout"]
        )
        response.raise_for_status()

        image = cv2.imdecode(
            np.frombuffer(response.content, np.uint8),
            cv2.IMREAD_COLOR
        )

        if image is None:
            raise ValueError("Invalid JPEG image")

        filename = data_dir / "latest.jpg"
        cv2.imwrite(str(filename), image)

        logging.info(
            "Image received: %dx%d, %d bytes",
            image.shape[1],
            image.shape[0],
            len(response.content)
        )

        result = analyze(str(filename))

        if result is None:
            logging.warning("Measurement rejected: low confidence")
            publish(status_topic, "error")
        else:
            pressure = result["pressure"]
            angle = result["angle"]
            timestamp = datetime.now().astimezone().isoformat(
                timespec="seconds"
            )

            publish(pressure_topic, f"{pressure:.3f}")
            publish(angle_topic, angle)
            publish(time_topic, timestamp)
            publish(status_topic, "online")

            logging.info(
                "MQTT measurement: %.3f bar, angle %d",
                pressure, angle
            )

    except Exception:
        logging.exception("Processing error")
        publish(status_topic, "error")

    time.sleep(camera["interval"])
