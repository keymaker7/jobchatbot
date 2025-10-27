import os
import requests
from typing import Optional
from tenacity import retry, wait_exponential, stop_after_attempt

try:
    import streamlit as st  # st.secrets 사용 가능 시 활용
except Exception:
    st = None

# 기본 모델 (secrets 또는 ENV로 재정의 가능)
API_URL = "gemini-2.5-pro-preview-09-2025"


def get_secret(key: str) -> Optional[str]:
    if st is not None:
        try:
            if key in st.secrets:
                val = st.secrets.get(key)
                if val:
                    return str(val)
        except Exception:
            pass
    return os.getenv(key)


def _endpoint() -> str:
    model = get_secret("API_URL") or API_URL
    if model.startswith("http"):
        return model
    return f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


@retry(wait=wait_exponential(multiplier=1, min=2, max=10), stop=stop_after_attempt(3))
def generate_answer(system_prompt: str, user_query: str, search_context: str, temperature: float = 0.6) -> str:
    api_key = get_secret("GOOGLE_API_KEY")
    if not api_key:
        return "API 키가 설정되지 않았어요. Streamlit Secrets 또는 환경변수를 확인해줘!"

    url = _endpoint()
    headers = {"Content-Type": "application/json"}
    body = {
        "systemInstruction": {
            "role": "system",
            "parts": [{"text": system_prompt}]
        },
        "contents": [
            {
                "role": "user",
                "parts": [{
                    "text": f"{search_context}\n\n사용자 질문: {user_query}"
                }]
            }
        ],
        "generationConfig": {
            "temperature": temperature,
            "topP": 0.9,
            "topK": 40,
            "maxOutputTokens": 1024
        }
    }

    resp = requests.post(f"{url}?key={api_key}", headers=headers, json=body, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception:
        return "답변을 생성하는 중 문제가 생겼어요. 잠시 후 다시 시도해줄래?"
