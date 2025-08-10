import os

SPORTS = [
    "Cricket","Football","Badminton","Running","Gym","Cycling","Swimming",
    "Kabaddi","Yoga","Basketball","Chess","Table Tennis"
]

BING_API_KEY = os.getenv("BING_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

SEARCH_RESULTS_PER_SPORT = int(os.getenv("SEARCH_RESULTS_PER_SPORT", "6"))
USER_AGENT = os.getenv("USER_AGENT", "Mozilla/5.0 (AssignmentBot)")

DB_URL = os.getenv("DB_URL", "sqlite:///./tournaments.db")
DEFAULT_COUNTRY = os.getenv("DEFAULT_COUNTRY", "India")
