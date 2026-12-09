# Gauge Reader for Home Assistant

An ESP32-CAM and OpenCV based reader for an analog pressure gauge. The app captures a still image from the camera, estimates the needle angle and pressure, and publishes the measurements to MQTT. Home Assistant entities are created through MQTT Discovery.

## Install

1. In Home Assistant, open **Settings → Apps → Install app**.
2. Open the repositories menu and add:
   `https://github.com/booroondook-eng/ha-gauge-reader`
3. Find **Gauge Reader**, install it, and open its Configuration tab.
4. Configure the camera snapshot URL and MQTT broker connection.
5. Start the app.

## Configuration

The app exposes camera, MQTT, and gauge calibration settings in the Home Assistant UI.

- **Camera URL**: ESP32-CAM snapshot endpoint.
- **Camera interval / timeout**: capture interval and HTTP timeout, in seconds.
- **MQTT host / port / username / password**: broker connection details.
- **MQTT topic**: base topic for published measurements.
- **MQTT discovery prefix**: normally `homeassistant`.
- **Gauge calibration**: pressure range, needle angle range, pivot coordinates, dial start/sweep angles, and minimum detected line length.

The default pivot coordinates and dial geometry are examples. Calibrate them for the image and gauge being used.

## Requirements

- Home Assistant OS or another Supervisor-based installation that supports apps.
- An ESP32-CAM (or compatible HTTP snapshot source) reachable from the Home Assistant host.
- An MQTT broker reachable from the app, with credentials if required.

## Development status

This repository is being prepared from a working installation. Source files and installation instructions will be completed after the current app implementation is transferred and checked.

## License

License not yet specified.
