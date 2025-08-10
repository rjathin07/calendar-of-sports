import os
from typing import Tuple
from .config import OPENAI_API_KEY, OPENAI_MODEL

if OPENAI_API_KEY:
    from openai import OpenAI
    client = OpenAI(api_key=OPENAI_API_KEY)
else:
    client = None

LEVELS = [
    "Corporate","School","College/University","Club/Academy",
    "District","State","Zonal/Regional","National","International"
]

def summarize_and_classify(text: str, title: str, sport: str) -> Tuple[str,str]:
    if not client:
        return (text[:300].strip(), "Unknown")

    prompt = f"""You are cleaning tournament info.
Title: {title}
Sport: {sport}
Context: {text}

1) Write a concise (<=50 words) factual summary.
2) Classify the likely level from: {', '.join(LEVELS)} or "Unknown".
Return JSON with keys: summary, level.
"""
    resp = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role":"user","content":prompt}],
        temperature=0.2,
    )
    content = resp.choices[0].message.content
    import json
    try:
        data = json.loads(content)
        return data.get("summary","")[:400], data.get("level","Unknown")
    except Exception:
        return content[:400], "Unknown"
