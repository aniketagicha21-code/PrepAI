# PrepAI

Production-style mock interview coach: **GPT-4** generates role-specific questions, **Whisper** transcribes recordings, and the API returns **structured scores** (clarity, structure, filler words, length, on-topic) persisted in **PostgreSQL**. Frontend: **React + Vite + Tailwind**. Backend: **FastAPI**.

## Local development

### Prerequisites

- Node.js 20+
- Python 3.11+
- Docker (for local PostgreSQL) or any PostgreSQL 16 instance
- OpenAI API key with access to the models you configure (`gpt-4o` and `whisper-1` recommended)

### 1. Start PostgreSQL

```bash
cd /path/to/PrepAI
docker compose up -d
```

### 2. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` — set `OPENAI_API_KEY` and confirm `DATABASE_URL` (default matches `docker-compose.yml`).

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
```

The frontend calls relative `/api` paths; in local dev Vite proxies them to port 8000.

```bash
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). Allow microphone access when recording.

## Environment variables

### Backend (`backend/.env`)

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | Yes | SQLAlchemy URL, e.g. `postgresql://user:pass@host:5432/dbname`. In production this is Neon's **pooled** URL, set by the Neon integration. `postgres://` URLs are normalized automatically. |
| `OPENAI_API_KEY` | Yes | OpenAI secret key. |
| `OPENAI_MODEL` | No | Chat model for questions + scoring (default `gpt-4o`). |
| `WHISPER_MODEL` | No | Default `whisper-1`. |
| `CORS_ORIGINS` | No | Only needed if the UI is served from a different origin than the API (not the case on Vercel). Default `http://localhost:5173`. |

The frontend needs no environment variables.

## Deploy — Vercel + Neon

The whole app is **one Vercel project** (`prep-ai`) on one domain:

- **Frontend:** `frontend/` is built with Vite and served as static files.
- **Backend:** `api/index.py` exposes the FastAPI app as a **Vercel Python Function**. `vercel.json` rewrites `/api/*` (and `/health`) to it, so the browser calls the API on the same origin: no CORS and no separate API URL.
- **Database:** **Neon** serverless Postgres, connected to the project through the Vercel Neon integration. It sets `DATABASE_URL` (pooled, used by the app) and `DATABASE_URL_UNPOOLED` (direct, for migrations and `pg_dump`/`pg_restore`). On Vercel the app uses SQLAlchemy's `NullPool` and relies on Neon's PgBouncer for pooling, since function instances are short-lived.

Setup:

1. Import the repo into Vercel with **Root Directory** = repository root (settings come from `vercel.json`).
2. Add the **Neon** integration (Storage → Neon) to the project, for Production and Preview.
3. Set `OPENAI_API_KEY` (and optionally `OPENAI_MODEL`, `WHISPER_MODEL`) for Production and Preview.
4. Deploy. Tables are created on first start if missing. Check `https://<your-domain>/api/health`.

**Audio uploads:** Vercel limits function request bodies to 4.5 MB. The recorder uses 32 kbps Opus and stops automatically after 5 minutes (~1.2 MB), and the API rejects anything over 4.4 MB with a clear message. Whisper accepts the browser's webm/mp4 directly, so no ffmpeg is needed.

The `Dockerfile` and `render.yaml` from the earlier Render deployment are kept for reference but are no longer used.

## API overview

- `POST /api/sessions` — body `{ "interview_type": "technical"|"behavioral"|"mixed", "role": "swe"|"ml_engineer"|"frontend"|"backend"|"full_stack" }` → creates session, five GPT questions, placeholder rows.
- `POST /api/sessions/{id}/answers` — `multipart/form-data`: `question_order` (0–4), `audio` file → Whisper + GPT scoring + DB update.
- `GET /api/sessions` — session summaries with averages and filler totals.
- `GET /api/sessions/improvement-series` — time series for charts.
- `GET /api/sessions/{id}` — full session with all answers.
- `GET /health` — health check for monitors.

## License

MIT — use freely in portfolios and interviews.
