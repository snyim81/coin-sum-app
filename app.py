from pathlib import Path
import time

import cv2
import numpy as np
import streamlit as st
from streamlit_image_coordinates import streamlit_image_coordinates

from coin_data import load_example_images
from coin_detector import decode_coin_image, detect_coins
from diff_detector import detect_difference_file, load_diff_answers


PROJECT_ROOT = Path(__file__).resolve().parent
COIN_DIRECTORY = PROJECT_ROOT / "sample_images" / "coins"
COIN_ANSWER_PATH = COIN_DIRECTORY / "answers.csv"
DIFF_DIRECTORY = PROJECT_ROOT / "sample_images" / "diff"
DIFF_ANSWER_PATH = DIFF_DIRECTORY / "answers.csv"


st.set_page_config(page_title="영상 처리 학습 앱", layout="wide")


def decode_uploaded_image(uploaded_file) -> np.ndarray:
    return decode_coin_image(uploaded_file.getvalue())


def format_counts(detection) -> dict[str, int]:
    return {
        "10원": detection.n_10,
        "50원": detection.n_50,
        "100원": detection.n_100,
        "500원": detection.n_500,
    }


def render_coin_tab():
    st.header("동전 합계")
    st.caption("예제 사진 또는 업로드한 사진에서 10·50·100·500원을 계산합니다.")

    source = st.radio(
        "사진 가져오기",
        ("예제 사진", "파일 업로드", "카메라"),
        horizontal=True,
    )

    image = None
    image_name = ""

    if source == "예제 사진":
        examples = load_example_images(COIN_DIRECTORY, COIN_ANSWER_PATH)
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
            st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), width="stretch")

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
                        for answer, _ in load_example_images(COIN_DIRECTORY, COIN_ANSWER_PATH)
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


def is_correct_difference_click(click_x: float, click_y: float, box) -> bool:
    inside_box = (
        box.x <= click_x <= box.x + box.width
        and box.y <= click_y <= box.y + box.height
    )
    center_distance = (
        (click_x - box.center_x) ** 2
        + (click_y - box.center_y) ** 2
    ) ** 0.5
    return inside_box or center_distance <= 30


def render_diff_tab():
    st.header("틀린 그림 찾기")

    diff_answers = load_diff_answers(DIFF_ANSWER_PATH)
    pair = st.selectbox("예제 선택", ["diff_01", "diff_02"])

    state_key = f"diff_state_{pair}"
    if state_key not in st.session_state:
        st.session_state[state_key] = {
            "started_at": time.time(),
            "found": set(),
            "reset": 0,
        }

    state = st.session_state[state_key]
    elapsed = int(time.time() - state["started_at"])
    remaining = max(0, 60 - elapsed)

    if st.button("다시 시작"):
        state["started_at"] = time.time()
        state["found"] = set()
        state["reset"] += 1
        st.rerun()

    st.metric("남은 시간", f"{remaining}초")
    st.metric("맞힌 개수", f"{len(state['found'])} / 5")

    if remaining == 0 and len(state["found"]) < 5:
        st.error("시간이 종료됐습니다.")
        return

    image_a_path = DIFF_DIRECTORY / f"{pair}_a.png"
    image_b_path = DIFF_DIRECTORY / f"{pair}_b.png"
    image_a = cv2.imread(str(image_a_path))
    image_b = cv2.imread(str(image_b_path))

    boxes = detect_difference_file(
        image_a_path,
        image_b_path,
        align_images=pair == "diff_02",
    )

    left_column, right_column = st.columns(2, gap="large")

    with left_column:
        st.subheader("A 사진 - 여기를 클릭")
        click = streamlit_image_coordinates(
            cv2.cvtColor(image_a, cv2.COLOR_BGR2RGB),
            width="stretch",
            key=f"diff_click_{pair}_{state['reset']}",
        )

    with right_column:
        st.subheader("B 사진")
        st.image(cv2.cvtColor(image_b, cv2.COLOR_BGR2RGB), width="stretch")

    if click is not None:
        click_x = float(click["x"])
        click_y = float(click["y"])

        matched_index = None
        for index, box in enumerate(boxes):
            if index not in state["found"] and is_correct_difference_click(click_x, click_y, box):
                matched_index = index
                break

        if matched_index is not None:
            state["found"].add(matched_index)
            st.success(f"정답입니다. {len(state['found'])}개 찾았습니다.")
            st.rerun()
        else:
            st.warning("틀렸습니다. 다른 위치를 찾아 보세요.")

    if len(state["found"]) == 5:
        st.success("모든 차이를 찾았습니다.")
    elif remaining > 0:
        time.sleep(1)
        st.rerun()


st.title("한국 동전 합계 및 틀린 그림 찾기")
coin_tab, diff_tab = st.tabs(["동전 합계", "틀린 그림 찾기"])

with coin_tab:
    render_coin_tab()

with diff_tab:
    render_diff_tab()
