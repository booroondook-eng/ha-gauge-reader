#!/bin/sh
set -eu

python - <<'PY'
import json
import yaml

with open("/data/options.json", encoding="utf-8") as f:
    o = json.load(f)

config = {
    "camera": {
        "url": o["camera_url"],
        "interval": o["camera_interval"],
        "timeout": o["camera_timeout"],
    },
    "mqtt": {
        "host": o["mqtt_host"],
        "port": o["mqtt_port"],
        "username": o["mqtt_username"],
        "password": o["mqtt_password"],
        "topic": o["mqtt_topic"],
        "discovery_prefix": o["mqtt_discovery_prefix"],
    },
    "gauge": {
        "min_pressure": o["gauge_min_pressure"],
        "max_pressure": o["gauge_max_pressure"],
        "min_angle": o["gauge_min_angle"],
        "max_angle": o["gauge_max_angle"],
        "center_x": o["gauge_center_x"],
        "center_y": o["gauge_center_y"],
        "start_angle": o["gauge_start_angle"],
        "sweep_angle": o["gauge_sweep_angle"],
        "min_line_length": o["gauge_min_line_length"],
    },
}

with open("/app/config.yaml", "w", encoding="utf-8") as f:
    yaml.safe_dump(config, f, sort_keys=False)
PY

exec python -u /app/main.py
