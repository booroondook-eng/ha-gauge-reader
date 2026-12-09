import cv2
import numpy as np
import yaml
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s"
)

with open("/app/config.yaml") as f:
    cfg = yaml.safe_load(f)

g = cfg["gauge"]

# Пороговые значения уверенности распознавания
MIN_CONTRAST = 20.0
MIN_MARGIN = 8.0

# Область циферблата, проверенная на контрольных снимках
CROP_X1, CROP_X2 = 235, 475
CROP_Y1, CROP_Y2 = 115, 355


def analyze(filename):
    image = cv2.imread(filename)

    if image is None:
        raise RuntimeError(f"Cannot open image: {filename}")

    if (image.shape[1] < CROP_X2 or
            image.shape[0] < CROP_Y2):
        raise RuntimeError(
            f"Image too small: {image.shape[1]}x{image.shape[0]}"
        )

    crop = image[
        CROP_Y1:CROP_Y2,
        CROP_X1:CROP_X2
    ]

    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

    cx = int(g["center_x"]) - CROP_X1
    cy = int(g["center_y"]) - CROP_Y1

    results = []

    for angle in range(360):
        a = np.radians(angle)
        dx, dy = np.cos(a), np.sin(a)
        nx, ny = -dy, dx

        relative = (angle - g["start_angle"]) % 360

        # Не рассматриваем направления за пределами шкалы
        if relative > g["sweep_angle"]:
            continue

        center_values = []
        side_values = []

        for r in range(20, 53):
            x = int(round(cx + dx * r))
            y = int(round(cy + dy * r))

            if not (0 <= x < 240 and 0 <= y < 240):
                continue

            center_values.append(gray[y, x])

            for offset in (-6, 6):
                sx = int(round(cx + dx * r + nx * offset))
                sy = int(round(cy + dy * r + ny * offset))

                if 0 <= sx < 240 and 0 <= sy < 240:
                    side_values.append(gray[sy, sx])

        if center_values and side_values:
            score = float(
                np.mean(side_values) - np.mean(center_values)
            )
            results.append((score, angle))

    if not results:
        logging.warning("No valid needle candidates")
        return None

    results.sort(reverse=True)

    best_score, best_angle = results[0]

    competitors = [
        (score, angle)
        for score, angle in results
        if abs((angle - best_angle + 180) % 360 - 180) > 12
    ]

    if not competitors:
        logging.warning("No alternative candidate")
        return None

    second_score, second_angle = competitors[0]
    margin = best_score - second_score

    logging.info(
        "Detection: angle=%d, contrast=%.1f, margin=%.1f",
        best_angle, best_score, margin
    )

    if best_score < MIN_CONTRAST or margin < MIN_MARGIN:
        logging.warning(
            "Low confidence: contrast=%.1f, margin=%.1f",
            best_score, margin
        )
        return None

    relative = (best_angle - g["start_angle"]) % 360

    pressure = (
        g["min_pressure"] +
        relative / g["sweep_angle"] *
        (g["max_pressure"] - g["min_pressure"])
    )

    # Диагностическое изображение на полном кадре
    result = image.copy()

    center_x = int(g["center_x"])
    center_y = int(g["center_y"])

    end_x = int(
        center_x + 65 * np.cos(np.radians(best_angle))
    )
    end_y = int(
        center_y + 65 * np.sin(np.radians(best_angle))
    )

    cv2.circle(
        result, (center_x, center_y), 4, (255, 0, 0), -1
    )
    cv2.line(
        result, (center_x, center_y),
        (end_x, end_y), (0, 0, 255), 2
    )

    cv2.putText(
        result,
        f"Pressure: {pressure:.2f} bar",
        (20, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8, (0, 180, 0), 2
    )

    cv2.putText(
        result,
        f"Angle: {best_angle}  Confidence: {margin:.1f}",
        (20, 60),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6, (255, 0, 0), 2
    )

    cv2.imwrite("/data/analysis.jpg", result)

    logging.info(
        "Pressure: %.3f bar | angle: %d | confidence margin: %.1f",
        pressure, best_angle, margin
    )

    return {
        "pressure": pressure,
        "angle": best_angle,
        "contrast": best_score,
        "margin": margin
    }


if __name__ == "__main__":
    filename = sys.argv[1] if len(sys.argv) > 1 else "/data/latest.jpg"
    analyze(filename)
