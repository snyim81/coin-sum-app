from pathlib import Path

import cv2
import numpy as np
import streamlit as st

from coin_data import load_example_images
from coin_detector import decode_coin_image, detect_coins


PROJECT_ROOT = Path(__file__).resolve().parent
COIN_DIRECTORY = PROJECT_ROOT / "sample_images" / "coins"
ANSWER_PATH = COIN_DIRECTORY / "answers.csv"


st.set_page_config(page_title="한국 동전 합계", layout="wide")


def decode_uploaded_image(uploaded_file) -> np.ndarray:
    return decode_coin_image(uploaded_file.getvalue())


def format_counts(detection) -> dict[str, int]:
    return {
        "10원": detection.n_10,
        "50원": detection.n_50,
        "100원": detection.n_100,
        "500원": detection.n_500,
    }


st.title("한국 동전 합계")
st.caption("예제 사진 또는 업로드한 사진에서 10·50·100·500원을 계산합니다.")

source = st.radio(
    "사진 가져오기",
    ("예제 사진", "파일 업로드", "카메라"),
    horizontal=True,
)

image = None
image_name = ""

if source == "예제 사진":
    examples = load_example_images(COIN_DIRECTORY, ANSWER_PATH)
    choices = {answer.file_name: image_path for answer, image_path in examples}
    image_name = st.selectbox("예제 선택", list(choices))
    image = cv2.imread(str(choices[image_name]))
elif source == "파일 업로드":
    uploaded_file = st.file_uploader("JPG 또는 PNG 선택", type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        try:
            image = decode_uploaded_image(uploaded_file)
            image_name = uploaded_file.name
        except ValueError as error:
            st.error(str(error))
else:
    camera_file = st.camera_input("카메라로 동전 사진 촬영")
    if camera_file is not None:
        try:
            image = decode_uploaded_image(camera_file)
            image_name = "카메라 사진"
        except ValueError as error:
            st.error(str(error))

if image is not None:
    left_column, right_column = st.columns([2, 1])

    with left_column:
        st.subheader("검출 사진")
        st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), use_container_width=True)

    with right_column:
        st.subheader("인식 결과")
        try:
            detection = detect_coins(image)
            counts = format_counts(detection)

            for denomination, count in counts.items():
                st.metric(denomination, f"{count}개")

            st.metric("합계", f"{detection.total_won:,}원")

            if image_name.startswith("coins_"):
                answer_by_name = {
                    answer.file_name: answer
                    for answer, _ in load_example_images(COIN_DIRECTORY, ANSWER_PATH)
                }
                answer = answer_by_name[image_name]
                if (
                    detection.n_10 == answer.n_10
                    and detection.n_50 == answer.n_50
                    and detection.n_100 == answer.n_100
                    and detection.n_500 == answer.n_500
                ):
                    st.success("정답 예제와 일치합니다.")
                else:
                    st.warning("정답 예제와 일부 차이가 있습니다.")
        except ValueError as error:
            st.error(str(error))
