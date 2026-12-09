from pathlib import Path

import cv2

from coin_data import load_coin_answers, load_example_images


PROJECT_ROOT = Path(__file__).resolve().parent.parent

COIN_DIRECTORY = PROJECT_ROOT / "sample_images" / "coins"
ANSWER_PATH = COIN_DIRECTORY / "answers.csv"


EXPECTED_TOTALS = {
    "coins_01_white.png": 760,
    "coins_02_dark.png": 1370,
    "coins_03_old10.png": 670,
    "coins_04_touching.png": 660,
    "coins_05_no500.png": 270,
    "coins_06_light.png": 710,
}


def test_answer_csv_has_all_example_rows():
    answers = load_coin_answers(ANSWER_PATH)

    assert len(answers) == 6
    assert {answer.file_name for answer in answers} == set(EXPECTED_TOTALS)


def test_each_answer_matches_its_calculated_count_and_total():
    answers = load_coin_answers(ANSWER_PATH)

    for answer in answers:
        assert answer.count == answer.n_10 + answer.n_50 + answer.n_100 + answer.n_500
        assert answer.total_won == (
            answer.n_10 * 10
            + answer.n_50 * 50
            + answer.n_100 * 100
            + answer.n_500 * 500
        )
        assert answer.total_won == EXPECTED_TOTALS[answer.file_name]


def test_every_answer_image_exists_and_is_readable():
    examples = load_example_images(COIN_DIRECTORY, ANSWER_PATH)

    assert len(examples) == 6
    for answer, image_path in examples:
        image = cv2.imread(str(image_path))
        assert image is not None, f"이미지를 읽을 수 없습니다: {answer.file_name}"
        assert image.shape[0] > 0
        assert image.shape[1] > 0
