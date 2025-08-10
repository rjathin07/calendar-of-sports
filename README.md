# GenAI Sports Tournaments – Assignment

A GenAI-powered solution that discovers **upcoming** sports tournaments in India (and globally, configurable), normalizes the data, and serves it via an API and a minimal UI.

**Tech stack**
- Python 3.10+
- FastAPI + Uvicorn (API)
- SQLite + SQLAlchemy (storage)
- Requests + BeautifulSoup (scraping)
- Optional: Bing Web Search API (discovery)
- Optional: OpenAI API (LLM for summarization + level classification)
- Plain HTML + JS UI

## Features
- Discovers tournaments for these sports:
  `Cricket, Football, Badminton, Running, Gym, Cycling, Swimming, Kabaddi, Yoga, Basketball, Chess, Table Tennis`
- Levels covered: Corporate, School, College/University, Club/Academy, District, State, Zonal/Regional, National, International (and "Unknown" when not derivable)
- Stores results in SQLite
- **GET /tournaments** returns JSON
- **POST /refresh** to trigger a fresh discovery pass
- Basic UI at `frontend/index.html` that hits the API and renders a table
- Sample output (CSV + JSON) in `sample_output/`

> The pipeline prefers *real* upcoming events. It relies on search results + on-page event metadata.
> Quality depends on available sources and API keys. See *Limitations* below.

## Quickstart

### 1) Create and activate a venv
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2) Set environment variables (optional but recommended)
```
# Bing Web Search (for discovery)
export BING_API_KEY="YOUR_BING_SEARCH_V7_KEY"

# OpenAI (for concise 50-word summaries + level classification)
export OPENAI_API_KEY="YOUR_OPENAI_KEY"
# Optionally override model
export OPENAI_MODEL="gpt-4o-mini"   # default used by code
```

> Without keys, the system still runs using a small built-in fallback list and simple heuristics.
> For real breadth, add keys.

### 3) Run API
```bash
uvicorn backend.app:app --reload
```
Visit API docs at: http://127.0.0.1:8000/docs

### 4) Open UI
Open `frontend/index.html` in your browser (or serve it via any static server).  
Make sure API is running on `http://127.0.0.1:8000`.

---

## Design & Approach

### High-level flow
1. **Discovery**: For each sport, we run web search queries like _"upcoming {sport} tournaments India 2025 site:org OR site:in"_ using Bing Web Search API.  
   - We fetch top-N results (configurable) and deduplicate by URL.
2. **Extraction**: For each candidate URL:
   - Fetch HTML, parse OpenGraph/JSON-LD (Event schema), meta description, and rich snippets.
   - Heuristically extract start/end dates with structured data or regex + `dateparser`.
   - Capture official tournament name, primary image, and any streaming hints (YouTube, Hotstar, JioCinema, SonyLIV, FanCode, etc.).
3. **GenAI Normalization** (optional, if `OPENAI_API_KEY` is set):
   - Classify **Level** from page text/title (Corporate/School/College/Club/District/State/Zonal/National/International).
   - Produce a **≤50-word** summary.
   - Validate that dates are in the future (relative to run time) and that this is indeed a tournament.
4. **Storage**: Upsert into SQLite via SQLAlchemy (unique on `official_url`).
5. **Serving**: `GET /tournaments` supports simple filtering (sport, level, date range).  
   `POST /refresh` re-runs the discovery job.
6. **UI**: Minimal table with search & filters calling the API.

### Scalability & Reliability
- **Pluggable providers**: discovery and extraction live in `backend/providers/` for easy extension (e.g., add a federated API for particular sports).
- **Idempotent upserts**: uses unique index on `official_url` to avoid duplicates.
- **Rate limits/backoff**: naive backoff for search and fetch; can be swapped for robust task queues (Celery/RQ) and schedulers (Cron).
- **Observability**: logs to console; can wire to Sentry/open-telemetry later.

### Edge cases handled
- Pages with no structured dates → regex + `dateparser`
- Multi-day events → `start_date` and `end_date`
- Undated announcements → discarded unless dates can be inferred
- Non-tournament pages (news, results) → filtered by heuristics + LLM validation (if enabled)

### Limitations / Future Work
- Web is messy; extraction is best-effort. Some pages lack clean data.
- Local tournaments (district/club) often post on Facebook/Instagram/Google Forms → harder to parse.
- Adding niche sources/APIs per sport will improve recall.
- Add background scheduler (e.g., cron) for periodic refresh.
- Add de-dup across different URLs pointing to same event via fuzzy matching.
- Add confidence score per tournament and exclude below threshold.
- Improve evaluation harness and automated tests.

---

## Endpoints
- `GET /tournaments`
  - Query params: `sport`, `level`, `from`, `to`, `limit` (defaults documented in code)
- `POST /refresh`
  - Body: `{ "sports": ["Cricket", "Football"], "limit": 5 }` (all by default)

---

## Sample DB schema
See `backend/models.py` (SQLAlchemy).

---

## License
MIT