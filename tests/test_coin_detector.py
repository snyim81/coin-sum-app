from pathlib import Path

import cv2
import numpy as np
import pytest

from coin_data import load_example_images
from coin_detector import decode_coin_image, detect_coin_file, detect_coins


PROJECT_ROOT = Path(__file__).resolve().parent.parent
COIN_DIRECTORY = PROJECT_ROOT / "sample_images" / "coins"
ANSWER_PATH = COIN_DIRECTORY / "answers.csv"


def test_detector_matches_all_coin_examples():
    examples = load_example_images(COIN_DIRECTORY, ANSWER_PATH)

    assert len(examples) == 6

    for answer, image_path in examples:
        detected = detect_coin_file(image_path)

        assert detected.n_10 == answer.n_10, answer.file_name
        assert detected.n_50 == answer.n_50, answer.file_name
        assert detected.n_100 == answer.n_100, answer.file_name
        assert detected.n_500 == answer.n_500, answer.file_name
        assert detected.count == answer.count, answer.file_name
        assert detected.total_won == answer.total_won, answer.file_name


def test_detector_handles_expected_totals():
    expected_totals = {
        "coins_01_white.png": 760,
        "coins_02_dark.png": 1370,
        "coins_03_old10.png": 670,
        "coins_04_touching.png": 660,
        "coins_05_no500.png": 270,
        "coins_06_light.png": 710,
    }

    examples = load_example_images(COIN_DIRECTORY, ANSWER_PATH)

    for answer, image_path in examples:
        detected = detect_coin_file(image_path)
        assert detected.total_won == expected_totals[answer.file_name]


def test_detector_rejects_empty_image():
    with pytest.raises(ValueError, match="유효한 이미지"):
        detect_coins(np.empty((0, 0, 3), dtype=np.uint8))


def test_decode_coin_image_accepts_png_bytes():
    image_path = COIN_DIRECTORY / "coins_01_white.png"

    image = decode_coin_image(image_path.read_bytes())

    assert image.shape[0] == 900
    assert image.shape[1] == 1200


def test_decode_coin_image_rejects_invalid_bytes():
    with pytest.raises(ValueError, match="이미지를 읽을 수 없습니다"):
        decode_coin_image(b"not an image")


def test_detector_accepts_grayscale_image():
    grayscale = np.zeros((120, 120), dtype=np.uint8)

    detected = detect_coins(grayscale)

    assert detected.count == 0
    assert detected.total_won == 0


def test_detector_rejects_small_image():
    small_image = np.zeros((50, 50, 3), dtype=np.uint8)

    with pytest.raises(ValueError, match="사진이 너무 작습니다"):
        detect_coins(small_image)


def test_detector_rejects_missing_file():
    missing_path = COIN_DIRECTORY / "missing.png"

    with pytest.raises(ValueError, match="이미지를 읽을 수 없습니다"):
        detect_coin_file(missing_path)
