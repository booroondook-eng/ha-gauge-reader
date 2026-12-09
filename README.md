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
- **MQTT topic**: pressure topic. Angle, status, last-update, and availability topics are derived from it.
- **MQTT discovery prefix**: normally `homeassistant`.
- **Pressure range**: minimum and maximum pressure values represented by the dial.
- **Pivot coordinates**: X and Y coordinates of the needle rotation axis in the full camera image.
- **Dial start angle / sweep angle**: starting direction and angular span of the scale, in degrees.

The default pivot coordinates and dial geometry are example values for a 640×480 image. Calibrate them for the image and gauge being used.

The current recognition implementation analyzes a fixed image region and uses fixed confidence thresholds. These are currently source-code constants, not UI options.

## Requirements

- Home Assistant OS or another Supervisor-based installation that supports apps.
- An ESP32-CAM (or compatible HTTP snapshot source) reachable from the Home Assistant host.
- An MQTT broker reachable from the app, with credentials if required.

## License

License not yet specified.
