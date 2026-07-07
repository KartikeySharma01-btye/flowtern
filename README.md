# Flowtern AI Agency OS

AI-powered lead generation and client acquisition platform for freelancers and agencies.

## What it does
1. Discovers businesses on Google Maps by niche + location
2. Audits their websites (speed, SSL, mobile, contact forms)
3. Scores and ranks leads 0-100
4. Generates personalized AI outreach emails via Groq (Llama 3)
5. Classifies replies and updates your CRM pipeline automatically
6. Supervision dashboard shows every agent run in real time

---

## Prerequisites
- Python 3.11+
- Node.js 18+
- Docker Desktop (for Postgres + Redis)

---

## Step 1 — Start the database and Redis

Open PowerShell in the `flowtern` folder and run:

```
docker-compose up -d
```

Wait 10 seconds for Postgres to be ready. Verify with:

```
docker ps
```

You should see `flowtern_postgres` and `flowtern_redis` running.

---

## Step 2 — Set up backend

Open a NEW PowerShell window, go to the backend folder:

```
cd E:\flowtern\backend
```

Create your .env file:

```
copy .env.example .env
```

Open `.env` in VS Code and fill in:
- `GROQ_API_KEY` — your Groq key from https://console.groq.com/keys
- `GOOGLE_PLACES_API_KEY` — from https://console.cloud.google.com (optional for now, needed for lead discovery)
- Leave everything else as-is for local dev

Create a Python virtual environment and install dependencies:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Run the backend:

```
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend is running at: http://localhost:8000
API docs (auto-generated): http://localhost:8000/docs

---

## Step 3 — Set up frontend

Open ANOTHER PowerShell window, go to the frontend folder:

```
cd E:\flowtern\frontend
npm install
npm run dev
```

Frontend is running at: http://localhost:5173

---

## Step 4 — Use the app

1. Open http://localhost:5173
2. Click "Sign up" and create your account
3. You're in — Dashboard loads automatically
4. Go to "New Campaign" → enter a niche and location → Launch
5. The AI agents run in the background — check "Agent Monitor" to watch them
6. Leads appear in "Leads" as they're discovered
7. Outreach drafts appear in "Outreach" for your approval before anything is sent

---

## API Docs

FastAPI auto-generates interactive docs at:
http://localhost:8000/docs

You can test every endpoint directly from the browser — no Postman needed.

---

## Folder structure

```
flowtern/
├── backend/
│   ├── app/
│   │   ├── agents/          # AI agents (discovery, audit, scoring, outreach, reply)
│   │   ├── api/             # FastAPI routes
│   │   ├── core/            # Config, DB, auth
│   │   ├── integrations/    # Google Places, Groq, PageSpeed
│   │   ├── models/          # Database tables
│   │   ├── schemas/         # Request/response shapes
│   │   └── utils/           # Scoring rules, prompts, agent logger
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── pages/           # Dashboard, Leads, Outreach, CRM, Monitoring
│       └── api/             # API client wrappers
└── docker-compose.yml       # Postgres + Redis
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI (Python) |
| Database | PostgreSQL via SQLAlchemy |
| Cache/Queue | Redis |
| AI / LLM | Groq API (Llama 3.3 70B) |
| Lead Discovery | Google Places API |
| Website Audit | Google PageSpeed Insights |
| Frontend | React + Vite |
| Containerization | Docker |
