from sqlalchemy import Column, Integer, String, Date, Text
from .db import Base

class Tournament(Base):
    __tablename__ = "tournaments"
    id = Column(Integer, primary_key=True, index=True)
    sport = Column(String(50), index=True)
    name = Column(String(300), index=True)
    level = Column(String(50), index=True)
    start_date = Column(Date, index=True, nullable=True)
    end_date = Column(Date, index=True, nullable=True)
    official_url = Column(String(1000), unique=True, index=True)
    streaming = Column(String(500), nullable=True)
    image = Column(String(1000), nullable=True)
    summary = Column(Text, nullable=True)
