from pathlib import Path

import pytest

from diff_detector import (
    detect_difference_file,
    load_diff_answers,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DIFF_DIRECTORY = PROJECT_ROOT / "sample_images" / "diff"
ANSWER_PATH = DIFF_DIRECTORY / "answers.csv"


def test_diff_answer_csv_has_two_five_box_pairs():
    answers = load_diff_answers(ANSWER_PATH)

    assert set(answers) == {"diff_01", "diff_02"}
    assert all(answer.n_diff == 5 for answer in answers.values())
    assert all(len(answer.boxes) == 5 for answer in answers.values())


@pytest.mark.parametrize("pair", ["diff_01", "diff_02"])
def test_detected_difference_centers_match_answer_boxes(pair):
    answers = load_diff_answers(ANSWER_PATH)
    detected = detect_difference_file(
        DIFF_DIRECTORY / f"{pair}_a.png",
        DIFF_DIRECTORY / f"{pair}_b.png",
        align_images=pair == "diff_02",
    )

    assert len(detected) == 5

    for answer_x, answer_y, answer_width, answer_height in answers[pair].boxes:
        answer_center_x = answer_x + answer_width / 2
        answer_center_y = answer_y + answer_height / 2

        minimum_center_error = min(
            ((box.center_x - answer_center_x) ** 2 + (box.center_y - answer_center_y) ** 2) ** 0.5
            for box in detected
        )
        assert minimum_center_error <= 30
