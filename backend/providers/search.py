import time, requests
from typing import List
from ..config import BING_API_KEY, DEFAULT_COUNTRY, SEARCH_RESULTS_PER_SPORT

def bing_search(query: str, count: int = 6) -> List[str]:
    if not BING_API_KEY:
        return []
    url = "https://api.bing.microsoft.com/v7.0/search"
    headers = {"Ocp-Apim-Subscription-Key": BING_API_KEY}
    params = {"q": query, "count": count, "responseFilter": "Webpages"}
    r = requests.get(url, headers=headers, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()
    urls = []
    for item in data.get("webPages", {}).get("value", []):
        u = item.get("url")
        if u:
            urls.append(u)
    return urls

def discover_urls_for_sport(sport: str, limit: int | None = None) -> List[str]:
    limit = limit or SEARCH_RESULTS_PER_SPORT
    queries = [
        f"upcoming {sport} tournaments {DEFAULT_COUNTRY} 2025 official site",
        f"{sport} championship schedule {DEFAULT_COUNTRY} 2025 tournament",
    ]
    urls = []
    for q in queries:
        try:
            urls.extend(bing_search(q, count=limit))
            time.sleep(0.6)
        except Exception:
            continue
    seen, unique = set(), []
    for u in urls:
        if u not in seen:
            seen.add(u); unique.append(u)
    return unique[:limit]
