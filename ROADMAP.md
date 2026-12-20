# Roadmap

Ideas, not promises; the order is not a priority.

## Documentation

- Real screenshots in place of the placeholders (docs/images/SCREENSHOTS.md).

## Quality

- Tests that run inside QGIS in the CI (tests/qgis), with a QGIS Docker image.
- Code style applied to every file (black, isort, flake8 through pre-commit).

## Interface

- A lighter strip with many servers: one "Servers 4/5" pill, detailed on click.

## Robot

- Make the robot draw: a line drawn in QGIS, followed point by point with Go to.
- A surveillance round: points to visit, a picture at each, a notification.
- Object detection on the camera (Frigate, a small YOLO model): cat, socks…
- A time-lapse of a cleaning, seen from the robot.

## Home automation

- Start cleaning when everyone is out, pause when someone comes back.
- The live map on Home Assistant's dashboard (lovelace-xiaomi-vacuum-map-card).
