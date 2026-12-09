from dataclasses import dataclass
from pathlib import Path
from functools import lru_cache

import cv2
import numpy as np


@dataclass(frozen=True)
class CoinDetection:
    n_10: int
    n_50: int
    n_100: int
    n_500: int

    @property
    def count(self) -> int:
        return self.n_10 + self.n_50 + self.n_100 + self.n_500

    @property
    def total_won(self) -> int:
        return (
            self.n_10 * 10
            + self.n_50 * 50
            + self.n_100 * 100
            + self.n_500 * 500
        )


def _orange_circle_centers(image: np.ndarray) -> list[tuple[int, int, float]]:
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(
        hsv,
        np.array([5, 80, 80], dtype=np.uint8),
        np.array([35, 255, 255], dtype=np.uint8),
    )

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    circles: list[tuple[int, int, float]] = []
    for contour in contours:
        if cv2.contourArea(contour) < 1000:
            continue
        (x, y), radius = cv2.minEnclosingCircle(contour)
        circles.append((round(x), round(y), radius))

    return circles


def _is_inside_orange_center(
    x: float,
    y: float,
    orange_circles: list[tuple[int, int, float]],
) -> bool:
    for orange_x, orange_y, orange_radius in orange_circles:
        distance = ((x - orange_x) ** 2 + (y - orange_y) ** 2) ** 0.5
        if distance < orange_radius * 1.15:
            return True
    return False


def _text_component_count(
    image: np.ndarray,
    center_x: float,
    center_y: float,
    radius: float,
) -> int:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    margin = radius * 0.38

    x1 = max(0, round(center_x - margin))
    x2 = min(gray.shape[1], round(center_x + margin))
    y1 = max(0, round(center_y - margin))
    y2 = min(gray.shape[0], round(center_y + margin))

    crop = gray[y1:y2, x1:x2]
    if crop.size == 0:
        return 0

    _, threshold = cv2.threshold(crop, 180, 255, cv2.THRESH_BINARY_INV)
    components, _ = cv2.findContours(
        threshold,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    count = 0
    for component in components:
        _, _, width, height = cv2.boundingRect(component)
        if width >= 8 and height >= 10:
            count += 1

    return count


def _text_edge_mask(
    image: np.ndarray,
    center_x: float,
    center_y: float,
    radius: float,
) -> np.ndarray:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    margin = radius * 0.42

    x1 = max(0, round(center_x - margin))
    x2 = min(gray.shape[1], round(center_x + margin))
    y1 = max(0, round(center_y - margin))
    y2 = min(gray.shape[0], round(center_y + margin))

    crop = gray[y1:y2, x1:x2]
    if crop.size == 0:
        return np.zeros((96, 96), dtype=np.uint8)

    crop = cv2.resize(crop, (96, 96), interpolation=cv2.INTER_AREA)
    return cv2.Canny(crop, 30, 90)


@lru_cache(maxsize=1)
def _load_text_templates() -> tuple[np.ndarray, np.ndarray]:
    template_path = (
        Path(__file__).resolve().parent
        / "sample_images"
        / "coins"
        / "coins_01_white.png"
    )
    image = cv2.imread(str(template_path))
    if image is None:
        return (
            np.zeros((96, 96), dtype=np.uint8),
            np.zeros((96, 96), dtype=np.uint8),
        )

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    candidates: list[tuple[str, float, float, float]] = []
    for contour in contours:
        if cv2.contourArea(contour) < 8000:
            continue
        (x, y), radius = cv2.minEnclosingCircle(contour)
        diameter = radius * 2
        if diameter >= 225:
            candidates.append(("500", x, y, radius))
        elif 205 <= diameter <= 225:
            candidates.append(("100", x, y, radius))

    template_500 = np.zeros((96, 96), dtype=np.uint8)
    template_100 = np.zeros((96, 96), dtype=np.uint8)
    for denomination, x, y, radius in candidates:
        text_mask = _text_edge_mask(image, x, y, radius)
        if denomination == "500":
            template_500 = text_mask
        else:
            template_100 = text_mask

    return template_500, template_100


def _is_500_by_text(
    image: np.ndarray,
    center_x: float,
    center_y: float,
    radius: float,
) -> bool:
    candidate = _text_edge_mask(image, center_x, center_y, radius)
    template_500, template_100 = _load_text_templates()

    if not np.any(template_500) or not np.any(template_100):
        return False

    score_500 = cv2.matchTemplate(
        candidate,
        template_500,
        cv2.TM_CCOEFF_NORMED,
    )[0][0]
    score_100 = cv2.matchTemplate(
        candidate,
        template_100,
        cv2.TM_CCOEFF_NORMED,
    )[0][0]

    return bool(score_500 > score_100)


def decode_coin_image(image_bytes: bytes) -> np.ndarray:
    if not image_bytes:
        raise ValueError("이미지 데이터가 비어 있습니다.")

    encoded = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("이미지를 읽을 수 없습니다. JPG 또는 PNG 파일을 선택해 주세요.")
    return image


def detect_coins(image: np.ndarray) -> CoinDetection:
    if image is None or image.size == 0:
        raise ValueError("유효한 이미지가 필요합니다.")

    if image.ndim == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    elif image.ndim == 3 and image.shape[2] == 1:
        image = cv2.cvtColor(image[:, :, 0], cv2.COLOR_GRAY2BGR)
    elif image.ndim != 3:
        raise ValueError("이미지 형식을 지원하지 않습니다.")

    height, width = image.shape[:2]
    if width < 100 or height < 100:
        raise ValueError("사진이 너무 작습니다. 가로·세로 100픽셀 이상으로 촬영해 주세요.")

    orange_circles = _orange_circle_centers(image)
    n_10 = len(orange_circles)

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    n_50 = 0
    n_100 = 0
    n_500 = 0
    medium_candidates: list[tuple[float, float, float, int]] = []

    for contour in contours:
        if cv2.contourArea(contour) < 8000:
            continue

        (center_x, center_y), radius = cv2.minEnclosingCircle(contour)
        if radius < 70:
            continue
        if _is_inside_orange_center(center_x, center_y, orange_circles):
            continue

        diameter = radius * 2

        if diameter >= 225:
            n_500 += 1
        elif diameter >= 205:
            component_count = _text_component_count(
                image,
                center_x,
                center_y,
                radius,
            )
            medium_candidates.append(
                (center_x, center_y, radius, component_count)
            )
        elif diameter >= 180:
            n_50 += 1

    if medium_candidates:
        if all(candidate[3] <= 1 for candidate in medium_candidates):
            for center_x, center_y, radius, _ in medium_candidates:
                if _is_500_by_text(image, center_x, center_y, radius):
                    n_500 += 1
                else:
                    n_100 += 1
        elif any(candidate[3] >= 3 for candidate in medium_candidates):
            for _, _, _, component_count in medium_candidates:
                if component_count >= 3:
                    n_500 += 1
                else:
                    n_100 += 1
        else:
            n_100 += len(medium_candidates)

    return CoinDetection(
        n_10=n_10,
        n_50=n_50,
        n_100=n_100,
        n_500=n_500,
    )


def detect_coin_file(image_path: str | Path) -> CoinDetection:
    path = Path(image_path)
    image = cv2.imread(str(path))
    if image is None:
        raise ValueError(f"이미지를 읽을 수 없습니다: {path}")
    return detect_coins(image)
