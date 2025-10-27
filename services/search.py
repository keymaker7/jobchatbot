import os
import requests
from typing import List, Dict, Optional

try:
    import streamlit as st
except Exception:
    st = None

CAREERNET_HOST_KEYWORDS = [
    "career.go.kr",
    "커리어넷",
    "직업백과",
]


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


def _google_cse_search(query: str, num: int = 6) -> List[Dict]:
    api_key = get_secret("GOOGLE_SEARCH_KEY")
    cse_id = get_secret("GOOGLE_CSE_ID")
    if not api_key or not cse_id:
        return []
    params = {
        "key": api_key,
        "cx": cse_id,
        "q": query,
        "num": max(1, min(num, 10)),
        "hl": "ko",
        "safe": "active",
    }
    resp = requests.get("https://www.googleapis.com/customsearch/v1", params=params, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    return data.get("items", [])


def search_careernet_first(query: str, num: int = 6) -> List[Dict]:
    items = _google_cse_search(query, num)

    def is_careernet(item: Dict) -> bool:
        link = item.get("link", "")
        title = item.get("title", "")
        snippet = item.get("snippet", "")
        haystack = f"{link} {title} {snippet}".lower()
        return any(k.lower() in haystack for k in CAREERNET_HOST_KEYWORDS)

    prioritized = sorted(items, key=lambda it: (not is_careernet(it), items.index(it)))

    results = []
    for it in prioritized:
        results.append({
            "title": it.get("title", ""),
            "link": it.get("link", ""),
            "snippet": it.get("snippet", ""),
            "is_careernet": is_careernet(it),
        })
    return results


def build_search_context(query: str, max_items: int = 5) -> str:
    results = search_careernet_first(query, num=max_items)
    if not results:
        return "검색 결과가 없어요. 키워드를 조금 바꿔 다시 시도해볼까?"
    lines = ["[검색 요약]"]
    for idx, r in enumerate(results, start=1):
        badge = "(커리어넷 우선) " if r["is_careernet"] else ""
        lines.append(f"{idx}. {badge}{r['title']} - {r['link']}\n요약: {r['snippet']}")
    if not any(r["is_careernet"] for r in results):
        lines.append("\n참고: '커리어넷 직업백과'에서 관련 페이지를 찾지 못했어요. 다른 신뢰 가능한 출처를 함께 보여줄게.")
    return "\n".join(lines)
