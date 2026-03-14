# ⚡ FlowState — AI-Powered Deep Work Tracker

> Build deep work habits and understand your productivity patterns with AI-generated insights.

[![CI](https://github.com/your-org/flowstate/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/flowstate/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## ✨ Features

- 🎯 **Focus Session Tracker** — Start/end deep work sessions with mood and energy ratings
- ⏱️ **Live Timer** — Real-time countdown with progress bar
- 🧠 **AI Insights** — Heuristic AI generates personalized productivity insights after every session
- 📊 **Analytics Dashboard** — 30-day focus charts, session history, goal tracking
- ⚡ **Weekly Reports** — Peak performance hours, streaks, distraction patterns
- 🔒 **JWT Auth** — Secure user accounts with bcrypt hashed passwords
- 🐳 **Docker-ready** — One command to run full stack

## 🚀 Quick Start

### Option A: Docker (recommended)

```bash
cp .env.example .env
docker compose up
```

Then open:
- Frontend: http://localhost:3000
- API docs: http://localhost:8000/api/docs

### Option B: Local Development

**Backend:**
```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements-dev.txt
cp .env.example .env
uvicorn src.backend.main:app --reload --port 8000
```

**Frontend:**
```bash
cd src/frontend
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

## 🗂️ Project Structure

```
flowstate/
├── src/
│   ├── backend/                # FastAPI Python backend
│   │   ├── main.py             # App entry point
│   │   ├── database.py         # SQLAlchemy config
│   │   ├── models/             # SQLAlchemy ORM models
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   ├── routers/            # API route handlers
│   │   ├── services/           # Business logic (auth, AI)
│   │   └── middleware/         # Request logging
│   └── frontend/               # Next.js 15 TypeScript frontend
│       ├── app/                # Next.js App Router pages
│       ├── components/         # React components
│       ├── hooks/              # Custom React hooks
│       └── lib/                # API client, storage utils
├── tests/
│   └── backend/                # pytest tests
├── docs/                       # Additional docs
├── .github/workflows/ci.yml    # GitHub Actions CI
├── Dockerfile                  # Multi-stage Docker build
├── docker-compose.yml          # Full stack compose
├── requirements.txt            # Python deps
└── README.md
```

## 📡 API Reference

Full interactive docs at **http://localhost:8000/api/docs** (Swagger UI).

### Key Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/users/register` | Register new user |
| POST | `/api/users/login` | Authenticate, get JWT |
| GET | `/api/users/me` | Current user profile |
| POST | `/api/sessions/start` | Start a focus session |
| POST | `/api/sessions/{id}/end` | End session + get AI insight |
| GET | `/api/sessions/active` | Active session (or null) |
| GET | `/api/sessions/` | List sessions |
| GET | `/api/stats/summary` | Today's stats |
| GET | `/api/stats/daily` | Daily stats (30d) |
| GET | `/api/stats/weekly-report` | Weekly report + AI insights |
| GET | `/api/insights/weekly` | Weekly AI insights |
| GET | `/api/insights/hourly-patterns` | Peak hour analysis |
| GET | `/api/health` | Health check |

### Authentication

All protected endpoints require a Bearer token:
```
Authorization: Bearer <jwt_token>
```

### Example: Start a session

```bash
curl -X POST http://localhost:8000/api/sessions/start \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Write blog post", "session_type": "deep_work", "planned_duration_minutes": 45, "energy_level": 4}'
```

## 🧪 Running Tests

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src/backend --cov-report=term-missing

# Lint
ruff check src/
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│  Browser (Next.js 15 + Tailwind)        │
│  Components: Dashboard, SessionPanel,   │
│  StatsChart, InsightsPanel              │
└────────────┬────────────────────────────┘
             │ REST API (JSON)
             ▼
┌─────────────────────────────────────────┐
│  FastAPI Backend                        │
│  Routers: users, sessions, stats,       │
│  insights                               │
│  Services: AuthService, AIInsights      │
└────────────┬────────────────────────────┘
             │ SQLAlchemy ORM
             ▼
┌─────────────────────────────────────────┐
│  SQLite (dev) / PostgreSQL (prod)       │
│  Tables: users, focus_sessions, tags    │
└─────────────────────────────────────────┘
```

**Key design decisions:**
- **SQLite default** for zero-config local deployment; swap `DATABASE_URL` for PostgreSQL in production
- **JWT auth** — stateless, no session store needed
- **Heuristic AI insights** — no external API calls, fully offline; easily upgradeable to LLM
- **Pydantic v2** for strict validation and auto-generated OpenAPI docs
- **Next.js App Router** for modern React patterns with server/client component split

## 🔧 Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | dev-secret | JWT signing key — **change in production!** |
| `DATABASE_URL` | sqlite:///./flowstate.db | Database connection string |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 60 | JWT token lifetime |
| `NEXT_PUBLIC_API_URL` | http://localhost:8000 | Backend URL for frontend |

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feat/my-feature`
3. Commit with conventional commits: `git commit -m "feat: add thing"`
4. Push and open a PR

## 📝 License

MIT © 2026 FlowState Contributors

## ⚠️ Known Limitations

- AI insights are heuristic-based (no LLM calls) — can be enhanced with Ollama/OpenAI
- No real-time sync between multiple browser tabs
- Frontend Docker build requires Node 22 (CI tested)
- No OAuth/social login (username+password only)
- Timer is browser-tab-local (refreshing loses elapsed time for active sessions, though sessions persist in DB)
