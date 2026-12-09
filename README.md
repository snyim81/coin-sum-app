# 문서 준비 중

이 저장소는 동전 합계 Streamlit 앱을 문서 우선 방식으로 준비 중입니다.

현재 기준 문서:

- [prd.md](prd.md): 요구사항과 완료 기준
- [plan.md](plan.md): 30분 단위 구현 단계와 검증 방법
- [AGENTS.md](AGENTS.md): AI 작업 규칙
- [status.md](status.md): 진행 기록
- [CLAUDE.md](CLAUDE.md): 에이전트 지시 링크

## 로컬 실행 준비

Windows PowerShell에서 프로젝트 루트로 이동한 뒤 다음 명령을 실행합니다.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

검증 명령:

```powershell
.\.venv\Scripts\python.exe -c "import streamlit, cv2, numpy, pytest"
.\.venv\Scripts\python.exe -m pytest -q
```

Streamlit 앱 실행:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501
```

브라우저에서 `http://localhost:8501`을 엽니다.

앱은 동전 합계 탭과 틀린 그림 찾기 탭을 제공합니다.

틀린 그림 탭은 A 사진 전체를 전체 폭으로 표시하고 제한 시간 안에 다른 위치를 클릭합니다.

## GitHub 게시 준비

프로젝트 루트에는 다음 항목이 포함됩니다.

- `app.py`: Streamlit 실행 파일
- `coin_data.py`: 예제 정답과 이미지 목록 읽기
- `coin_detector.py`: OpenCV 기반 동전 검출
- `requirements.txt`: 배포 의존성
- `sample_images/coins/`: 공개 예제 이미지와 정답표
- `tests/`: pytest 테스트

업로드한 사용자 사진은 앱 메모리에서만 처리하며 저장소나 외부 서비스에 저장하지 않습니다.
`.venv`, 캐시 및 파이썬 컴파일 파일은 `.gitignore`에 포함됩니다.

## Streamlit Community Cloud 게시

1. 이 프로젝트를 GitHub 공개 또는 비공개 저장소로 게시합니다.
2. Streamlit Community Cloud에서 저장소를 선택합니다.
3. 메인 파일로 `app.py`를 지정합니다.
4. 브랜치와 루트 디렉터리는 저장소 루트로 설정합니다.
5. 배포 후 위 예제 6장과 파일 업로드를 확인합니다.

실제 GitHub push와 Streamlit 배포는 사용자 계정 인증과 저장소 권한이 필요합니다.

## 공개 앱

https://coin-sum-app-8kaatspyi4gycypsc3fo5l.streamlit.app/
