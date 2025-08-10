from pydantic import BaseModel
from datetime import date
from typing import Optional, List

class TournamentOut(BaseModel):
    id: int
    sport: str
    name: str
    level: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    official_url: str
    streaming: Optional[str] = None
    image: Optional[str] = None
    summary: Optional[str] = None

    class Config:
        from_attributes = True

class RefreshRequest(BaseModel):
    sports: Optional[List[str]] = None
    limit: Optional[int] = None
