import os
from dotenv import load_dotenv
import streamlit as st
from services.search import build_search_context
from services.gemini_client import generate_answer, API_URL as DEFAULT_API_URL

# 환경변수 로드 (로컬 개발용)
load_dotenv()

# 시스템 프롬프트 로드
PROMPT_PATH = os.path.join(os.path.dirname(__file__), "prompts", "system_prompt.txt")
with open(PROMPT_PATH, "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

st.set_page_config(page_title="알쏭달쏭 진로 챗봇", page_icon="")
st.title("알쏭달쏭 진로 챗봇")
st.caption("커리어넷 직업백과를 우선으로 검색해 알려주는 초등 진로 도우미")


def resolve_api_url() -> str:
    try:
        if "API_URL" in st.secrets:
            return str(st.secrets.get("API_URL"))
    except Exception:
        pass
    return os.getenv("API_URL") or DEFAULT_API_URL


def has_key(name: str) -> bool:
    try:
        if name in st.secrets:
            return True
    except Exception:
        pass
    return bool(os.getenv(name))

# 사이드바: 상태/설정
with st.sidebar:
    st.subheader("설정")
    st.write("모델:", resolve_api_url())
    missing = []
    for k in ("GOOGLE_API_KEY", "GOOGLE_CSE_ID", "GOOGLE_SEARCH_KEY"):
        if not has_key(k):
            missing.append(k)
    if missing:
        st.warning("다음 값이 비어 있어요 (Secrets 또는 ENV): " + ", ".join(missing))

if "messages" not in st.session_state:
    st.session_state.messages = []

# 기존 대화 렌더링
for role, content in st.session_state.messages:
    with st.chat_message(role):
        st.markdown(content)

query = st.chat_input(placeholder="어떤 직업이 궁금하니? 예: 유튜버, 수의사, 게임 디자이너")
if query:
    # 사용자 메시지
    st.session_state.messages.append(("user", query))
    with st.chat_message("user"):
        st.markdown(query)

    # 검색 컨텍스트 구성 (커리어넷 우선)
    context = build_search_context(query)

    with st.chat_message("assistant"):
        with st.spinner("생각을 모으는 중..."):
            answer = generate_answer(SYSTEM_PROMPT, query, context)
        st.markdown(answer)
    st.session_state.messages.append(("assistant", answer))

# 우측 하단 안내 박스
st.markdown(
    """
    <style>
    #alssong-badge {
        position: fixed;
        right: 16px;
        bottom: 16px;
        background: rgba(255,255,255,0.95);
        border: 1px solid #e8e8e8;
        padding: 10px 12px;
        border-radius: 10px;
        font-size: 12px;
        line-height: 1.2;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        z-index: 9999;
    }
    </style>
    <div id="alssong-badge">
      <div><strong>AI정보교육 중심 선도학교</strong></div>
      <div>디지털 기반 학생 맞춤형 교육 선도학교</div>
      <div>keymaker_효행초</div>
    </div>
    """,
    unsafe_allow_html=True,
)
