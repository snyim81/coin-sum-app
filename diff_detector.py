from dataclasses import dataclass
from pathlib import Path
import csv

import cv2
import numpy as np


@dataclass(frozen=True)
class DiffAnswer:
    pair: str
    n_diff: int
    boxes: list[tuple[int, int, int, int]]


@dataclass(frozen=True)
class DifferenceBox:
    x: int
    y: int
    width: int
    height: int

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2

    @property
    def center_y(self) -> float:
        return self.y + self.height / 2


def load_diff_answers(csv_path: str | Path) -> dict[str, DiffAnswer]:
    path = Path(csv_path)
    answers: dict[str, DiffAnswer] = {}

    with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        required_columns = {"pair", "n_diff", "boxes", "note"}
        missing = required_columns.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"틀린 그림 정답 CSV 컬럼이 없습니다: {', '.join(sorted(missing))}")

        for row in reader:
            boxes: list[tuple[int, int, int, int]] = []
            for box_text in row["boxes"].split(";"):
                parts = [int(value.strip()) for value in box_text.split(",")]
                if len(parts) != 4:
                    raise ValueError(f"틀린 그림 좌표 형식이 잘못되었습니다: {box_text}")
                boxes.append((parts[0], parts[1], parts[2], parts[3]))

            n_diff = int(row["n_diff"])
            if n_diff != len(boxes):
                raise ValueError(f"{row['pair']}: n_diff와 boxes 개수가 다릅니다.")

            answers[row["pair"]] = DiffAnswer(
                pair=row["pair"],
                n_diff=n_diff,
                boxes=boxes,
            )

    return answers


def align_second_image(image_a: np.ndarray, image_b: np.ndarray) -> np.ndarray:
    gray_a = cv2.cvtColor(image_a, cv2.COLOR_BGR2GRAY)
    gray_b = cv2.cvtColor(image_b, cv2.COLOR_BGR2GRAY)

    orb = cv2.ORB_create(3000)
    keypoints_a, descriptors_a = orb.detectAndCompute(gray_a, None)
    keypoints_b, descriptors_b = orb.detectAndCompute(gray_b, None)

    if descriptors_a is None or descriptors_b is None:
        return image_b.copy()

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    matches = matcher.knnMatch(descriptors_b, descriptors_a, k=2)
    good_matches = [
        match
        for match, neighbor in matches
        if match.distance < neighbor.distance * 0.75
    ]

    if len(good_matches) < 5:
        return image_b.copy()

    points_b = np.float32([
        keypoints_b[match.queryIdx].pt
        for match in good_matches
    ])
    points_a = np.float32([
        keypoints_a[match.trainIdx].pt
        for match in good_matches
    ])

    transform, inliers = cv2.estimateAffinePartial2D(
        points_b,
        points_a,
        method=cv2.RANSAC,
        ransacReprojThreshold=3,
    )

    if transform is None:
        return image_b.copy()

    return cv2.warpAffine(
        image_b,
        transform,
        (image_b.shape[1], image_b.shape[0]),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REFLECT,
    )


def detect_difference_boxes(
    image_a: np.ndarray,
    image_b: np.ndarray,
    align_images: bool = True,
) -> list[DifferenceBox]:
    if image_a is None or image_b is None:
        raise ValueError("두 틀린 그림 사진이 모두 필요합니다.")

    if image_a.shape[:2] != image_b.shape[:2]:
        raise ValueError("두 사진의 크기가 같아야 합니다.")

    aligned_b = align_second_image(image_a, image_b) if align_images else image_b.copy()

    difference = np.max(
        cv2.absdiff(image_a, aligned_b),
        axis=2,
    ).astype(np.uint8)
    _, binary = cv2.threshold(difference, 30, 255, cv2.THRESH_BINARY)

    contours, _ = cv2.findContours(
        binary,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    candidates: list[tuple[float, float, float, DifferenceBox]] = []
    for contour in contours:
        area = cv2.contourArea(contour)
        x, y, width, height = cv2.boundingRect(contour)
        if area >= 200:
            box = DifferenceBox(x, y, width, height)
            candidates.append((box.center_x, box.center_y, area, box))

    boxes: list[DifferenceBox] = []
    for center_x, center_y, _, box in sorted(
        candidates,
        key=lambda candidate: candidate[2],
        reverse=True,
    ):
        too_close = any(
            ((center_x - kept.center_x) ** 2 + (center_y - kept.center_y) ** 2) ** 0.5
            < 75
            for kept in boxes
        )
        if not too_close:
            boxes.append(box)
        if len(boxes) == 5:
            break

    return boxes


def detect_difference_file(
    image_a_path: str | Path,
    image_b_path: str | Path,
    align_images: bool = True,
) -> list[DifferenceBox]:
    image_a = cv2.imread(str(image_a_path))
    image_b = cv2.imread(str(image_b_path))
    if image_a is None or image_b is None:
        raise ValueError("틀린 그림 이미지 중 하나를 읽을 수 없습니다.")
    return detect_difference_boxes(image_a, image_b, align_images)
