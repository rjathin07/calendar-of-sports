from fastapi import FastAPI, Depends, Body
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import date, datetime
from typing import List, Optional

from .db import Base, engine, get_db
from .models import Tournament
from .schemas import TournamentOut, RefreshRequest
from .config import SPORTS
from .providers.search import discover_urls_for_sport
from .providers.extract import extract_from_url
from .genai import summarize_and_classify

Base.metadata.create_all(bind=engine)

app = FastAPI(title="GenAI Sports Tournaments API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/tournaments", response_model=List[TournamentOut])
def list_tournaments(
    sport: Optional[str] = None,
    level: Optional[str] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    limit: int = 200,
    db: Session = Depends(get_db),
):
    q = db.query(Tournament)
    if sport:
        q = q.filter(Tournament.sport == sport)
    if level:
        q = q.filter(Tournament.level == level)
    if from_date:
        q = q.filter(Tournament.start_date >= from_date)
    if to_date:
        q = q.filter(Tournament.end_date <= to_date)
    q = q.order_by(Tournament.start_date.asc().nulls_last())
    return q.limit(limit).all()

@app.post("/refresh")
def refresh(req: RefreshRequest = Body(default=None), db: Session = Depends(get_db)):
    sports = req.sports or SPORTS
    per_sport = req.limit or 6
    added = 0
    for sport in sports:
        urls = discover_urls_for_sport(sport, limit=per_sport)
        for url in urls:
            try:
                data = extract_from_url(url)
            except Exception:
                continue
            sd, ed = data.get("start_date"), data.get("end_date")
            if not sd or sd < date.today():
                continue

            summary, level = summarize_and_classify(
                text=(data.get("meta_desc") or ""),
                title=data.get("name",""),
                sport=sport
            )

            existing = db.query(Tournament).filter(Tournament.official_url == url).first()
            if existing:
                existing.sport = sport
                existing.name = data.get("name","")
                existing.level = level
                existing.start_date = sd
                existing.end_date = ed
                existing.image = data.get("image")
                existing.streaming = data.get("streaming")
                existing.summary = summary
            else:
                db.add(Tournament(
                    sport=sport,
                    name=data.get("name",""),
                    level=level,
                    start_date=sd,
                    end_date=ed,
                    official_url=url,
                    streaming=data.get("streaming"),
                    image=data.get("image"),
                    summary=summary
                ))
                added += 1
            db.commit()
    return {"status":"ok","added":added}

@app.get("/health")
def health():
    return {"ok": True, "time": datetime.utcnow().isoformat()}
