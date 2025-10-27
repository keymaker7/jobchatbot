# 알쏭달쏭 진로 챗봇 (Streamlit)

초등학생 눈높이로 직업을 설명하고, 커리어넷 직업백과를 우선으로 검색해 답하는 챗봇.

## 로컬 실행
```bash
python -m venv .venv
# Windows PowerShell
. .venv/Scripts/Activate.ps1
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## 환경설정
- 로컬: `.env` 또는 시스템 환경변수 사용 (`GOOGLE_API_KEY`, `GOOGLE_CSE_ID`, `GOOGLE_SEARCH_KEY`, 선택적 `API_URL`)
- 배포(Streamlit Cloud 권장): `secrets.toml` 사용
  - `.streamlit/secrets.toml.example` 내용을 Streamlit Cloud의 Secrets에 붙여넣고 값을 채우세요.

## GitHub 배포
```bash
cd alssong-career-bot
git init
git add .
git commit -m "init: alssong career bot"
# GitHub CLI가 설치되어 있고 로그인되어 있다면 한 줄로 원격 생성+푸시
gh repo create alssong-career-bot --private --source . --remote origin --push -y
# CLI가 없다면 GitHub에서 빈 저장소를 만들고 아래 명령으로 연결하세요.
# git remote add origin https://github.com/<YOUR_ID>/alssong-career-bot.git
# git branch -M main
# git push -u origin main
```

## Streamlit Cloud 배포
1. Streamlit Cloud 접속 후 New app > GitHub repo 연결
2. Python 버전 3.10+ 선택, 런 명령: `streamlit run streamlit_app.py`
3. Secrets에 아래 키 추가
```
GOOGLE_API_KEY = "..."
GOOGLE_CSE_ID = "..."
GOOGLE_SEARCH_KEY = "..."
API_URL = "gemini-2.5-pro-preview-09-2025"
```
4. 배포 후 사이드바에 모델명과 누락된 키 경고가 표시됩니다.
