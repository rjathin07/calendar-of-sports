import re, requests, json
from bs4 import BeautifulSoup
from dateutil.parser import parse as dtparse
import dateparser

def safe_get(url: str, timeout: int = 20):
    r = requests.get(url, headers={"User-Agent":"Mozilla/5.0 (AssignmentBot)"}, timeout=timeout)
    r.raise_for_status()
    return r.text

def extract_og(soup):
    og = {}
    for p in soup.find_all("meta"):
        if p.get("property") and p["property"].startswith("og:"):
            og[p["property"][3:]] = p.get("content")
    return og

def extract_jsonld(soup):
    events = []
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string or "{}")
            if isinstance(data, dict):
                data = [data]
            for item in data:
                if item.get("@type") in ["Event", "SportsEvent", "CompetitionEvent"]:
                    events.append(item)
        except Exception:
            continue
    return events

DATE_RE = re.compile(r"(\b\d{1,2}\s+\w+\s+20\d{2}\b|\b20\d{2}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/20\d{2}\b)")

def try_parse_date(text):
    return dateparser.parse(text, settings={"PREFER_DATES_FROM":"future"})

def extract_from_url(url: str):
    html = safe_get(url)
    soup = BeautifulSoup(html, "html.parser")

    title = (soup.title.string.strip() if soup.title and soup.title.string else "")[:300]
    og = extract_og(soup)
    image = og.get("image") or ""
    meta_desc = ""
    m = soup.find("meta", attrs={"name":"description"})
    if m and m.get("content"):
        meta_desc = m["content"]

    start_date = end_date = None
    name = og.get("title") or title
    for ev in extract_jsonld(soup):
        if not name and ev.get("name"):
            name = ev.get("name")
        sd = ev.get("startDate") or ev.get("startDateLocal")
        ed = ev.get("endDate") or ev.get("endDateLocal")
        if sd:
            try: start_date = dtparse(sd).date()
            except: pass
        if ed:
            try: end_date = dtparse(ed).date()
            except: pass
        if start_date or end_date:
            break

    if not start_date or not end_date:
        texts = " ".join([title, meta_desc])[:2000]
        for m in DATE_RE.findall(texts):
            d = try_parse_date(m)
            if d and not start_date:
                start_date = d.date()
            elif d and not end_date:
                end_date = d.date()
        if start_date and not end_date:
            end_date = start_date

    body_text = soup.get_text(" ", strip=True).lower()[:5000]
    streaming = None
    for s in ["youtube","hotstar","jiocinema","sonyliv","fancode","prime video","espn+","disney+"]:
        if s in body_text:
            streaming = s
            break

    return {
        "name": name or "Unknown Tournament",
        "start_date": start_date,
        "end_date": end_date,
        "image": image,
        "meta_desc": meta_desc[:500],
        "streaming": streaming,
    }
