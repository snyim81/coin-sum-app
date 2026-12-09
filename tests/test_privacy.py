from pathlib import Path

from coin_detector import decode_coin_image, detect_coins


PROJECT_ROOT = Path(__file__).resolve().parent.parent
COIN_DIRECTORY = PROJECT_ROOT / "sample_images" / "coins"
ANSWER_PATH = COIN_DIRECTORY / "answers.csv"


def test_image_processing_does_not_create_or_modify_files():
    before = {path.relative_to(PROJECT_ROOT) for path in PROJECT_ROOT.rglob("*") if path.is_file()}

    image_bytes = (COIN_DIRECTORY / "coins_01_white.png").read_bytes()
    image = decode_coin_image(image_bytes)
    detect_coins(image)

    after = {path.relative_to(PROJECT_ROOT) for path in PROJECT_ROOT.rglob("*") if path.is_file()}

    assert before == after


def test_app_and_detector_source_have_no_image_write_operations():
    app_source = (PROJECT_ROOT / "app.py").read_text(encoding="utf-8")
    detector_source = (PROJECT_ROOT / "coin_detector.py").read_text(encoding="utf-8")

    forbidden_operations = ("cv2.imwrite", ".save(", "write_bytes", "open(.*[\"\']w")
    for operation in forbidden_operations:
        assert operation not in app_source
        assert operation not in detector_source
