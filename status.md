# 진행 상태

최종 갱신: 2026-12-09

## 현재 상태

- 단계: 틀린 그림 기능 복원 구현 중
- 구현 완료: 프로젝트 환경, 예제 데이터 읽기 모듈, 영상 처리 동전 검출, Streamlit 동전 탭, 입력 오류 처리, 게시 준비, 최종 테스트
- 확인 대기: 틀린 그림 탭 스모크 검증과 재배포 확인

## 완료된 작업

- 예제 동전 정답표 확인
- 예제 출처 메모 확인
- 동전 앱 전용 `prd.md` 초안 작성
- 동전 앱 전용 `plan.md` 초안 작성
- `AGENTS.md` 초안 작성
- `CLAUDE.md`의 지시 링크 확인
- 문서 간 상호 모순 점검 수행
- 단계 0 기준 확인: 예제 사진 6장과 `coins/answers.csv` 존재 확인
- 단계 0 `.venv` 확인: 이 폴더에 `.venv`가 아직 없음
- 단계 1 완료: 이 폴더에 `.venv` 생성
- 단계 1 완료: Streamlit, OpenCV, NumPy, pytest 설치
- 단계 1 완료: `requirements.txt`와 `.gitignore` 작성
- 단계 2 완료: `coin_data.py`로 CSV와 예제 이미지 읽기 구현
- 단계 2 완료: `tests/test_coin_data.py`로 행 수와 합계 검증 테스트 작성
- 단계 3 완료: `coin_detector.py`로 원형 윤곽과 지름 기반 동전 검출 구현
- 단계 3 완료: `tests/test_coin_detector.py`로 6개 예제 정답 비교 테스트 작성
- 단계 4 완료: `app.py`에 예제 선택, 파일 업로드, 카메라 입력 구현
- 단계 4 완료: 종류별 개수와 총합 금액 화면 표시 구현
- 단계 5 완료: 회색조 이미지와 작은 이미지를 명시적으로 처리
- 단계 5 완료: 업로드 바이트 디코딩과 잘못된 이미지 오류 처리 구현
- 단계 6 완료: 로컬 Git 저장소 초기화
- 단계 6 완료: `.streamlit/config.toml`과 게시 안내 작성
- 단계 6 완료: 업로드 폴더와 비밀 파일 제외 규칙 추가
- 단계 7 완료: 개인정보 테스트와 최종 pytest 테스트 고정

## 다음 단계

모든 구현, GitHub 푸시와 Streamlit Community Cloud 배포가 완료됐습니다.

## 검증 기록

- 문서 상호 점검 수행: 완료
- 동전 앱 문서의 핵심 규칙이 일치함: 딥러닝 제외, `.venv` 사용, 사진 저장 금지, 단계별 확인, 마지막 pytest
- Markdown 오류 검사: 오류 없음
- 틀린 그림 요구사항 복원: 동전 앱과 함께 동작하도록 문서 수정 예정
- 구현 단계 번호 점검: 0부터 7까지 연속됨
- 단계 0 검증: 예제 6장과 정답표 6행 확인 완료
- 단계 1 검증: Python 3.14.5에서 Streamlit 1.68.0, OpenCV 5.1.0, NumPy 2.5.5, pytest 9.2.0 임포트 성공
- 단계 1 검증: `python -m pytest --version` 성공
- 단계 1 검증: `python -m pip check`에서 깨진 의존성 없음
- 단계 1 원인 기록: 최초 패키지 설치 도구가 로컬 `.venv`에 패키지를 설치하지 않아 임포트 실패; 로컬 Python의 pip로 재설치하여 해결
- 단계 2 검증: `python -m pytest tests/test_coin_data.py -q` 결과 `3 passed in 0.13s`
- 단계 2 원인 기록: CSV에 UTF-8 BOM이 있어 `utf-8-sig`로 읽도록 구현함
- 단계 3 검증: `python -m pytest tests/test_coin_detector.py -q` 결과 `4 passed in 0.28s`
- 단계 3 검증: `python -m pytest -q` 결과 `7 passed in 0.35s`
- 단계 3 원인 기록: 조명 예제에서 지름만으로 500원과 100원을 구분할 수 없어 중앙 글자 윤곽 템플릿을 제한적으로 추가함
- 단계 4 검증: 첫 예제 화면에서 10원 1개, 50원 1개, 100원 2개, 500원 1개, 합계 760원 확인
- 단계 4 검증: 두 번째 예제 화면에서 합계 1,370원 확인
- 단계 4 검증: 파일 업로드에 예제 PNG 업로드 후 합계 760원 확인
- 단계 4 검증: 카메라 모드에서 브라우저 카메라 권한 안내와 촬영 화면 표시 확인
- 단계 5 검증: 회색조 120×120 이미지는 정상 처리되고 작은 50×50 이미지는 크기 오류 반환
- 단계 5 검증: 유효한 PNG 바이트 디코딩과 잘못된 바이트 거절 테스트 통과
- 단계 5 검증: `python -m pytest -q` 결과 `11 passed in 0.37s`
- 단계 6 검증: 전체 pytest `11 passed in 0.37s`
- 단계 6 검증: 로컬 Git 저장소가 초기화됨
- 단계 6 검증: GitHub 원격과 저장소 계정은 미구성, 실제 push 및 Cloud 배포 미실행
- 단계 6 검증: `python -m pip check` 결과 `No broken requirements found`
- 단계 6 검증: `.venv`, 캐시, `.vscode`가 Git 상태에서 제외됨
- 단계 7 검증: 개인정보 테스트 `2 passed`
- 단계 7 검증: 전체 pytest `13 passed in 1.06s`- 계정 인증: GitHub CLI에서 `hcmhcm8686` 계정 로그인 확인
- 계정 인증: Streamlit Community Cloud가 `snyim81` 계정으로 로그인 확인
- 계정 인증: GitHub에 `snyim81/coin-sum-app` 공개 저장소 생성 확인
- 계정 인증 대기: 기존 커밋 푸시 권한은 hcmhcm8686 자격 증명으로 거절됨
- 계정 인증 완료: GitHub CLI에서 snyim81 활성 계정 확인
- 계정 인증: `git push -u origin master` 성공
- 배포 성공: Streamlit 앱 배포 요청 제출 성공
- 배포 URL: https://coin-sum-app-8kaatspyi4gycypsc3fo5l.streamlit.app/
- 배포 경로: `snyim81/coin-sum-app/master/app.py`
- 배포 실패 원인: Streamlit Cloud에서 `opencv-python-headless==5.1.0`을 찾지 못함
- 배포 수정: 실제 배포 가능한 패키지 버전 `opencv-python-headless==5.1.0.95`로 변경
- 배포 재검증: `pip check` 성공 및 전체 pytest `13 passed in 1.05s`
- 배포 성공: 공개 앱에서 `한국 동전 합계` 화면과 첫 예제 760원 결과 확인
- 기능 복원: 틀린 그림 검출 모듈과 테스트 추가
- UI 수정: 틀린 그림 탭의 A 사진과 B 사진을 한 화면 좌우로 배치
- 기능 복원: diff 예제 두 쌍의 차이 상자 중심 검증 3개 테스트 통과
- UI 검증: 로컬 포트 8502에서 틀린 그림 탭 좌/우 배치 확인
- 배포 커밋: `8aa69d4 Add side-by-side spot-the-difference game`
## 확인이 필요한 사항

1. 동전 500원이 없는 사진에서 기준 동전을 사용자가 직접 지정할지 여부
2. 옛 10원 지름을 별도 클래스 또는 기존 10원 금액으로 처리할지 여부
3. GitHub 저장소 공개 범위와 Streamlit 앱 제목 또는 표시 문구
