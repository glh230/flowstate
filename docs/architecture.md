# FlowState Architecture

## System Overview

```
┌──────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                             │
│                                                                  │
│  ┌─────────────────┐  ┌──────────────┐  ┌───────────────────┐  │
│  │  SessionPanel   │  │  StatsChart  │  │  InsightsPanel    │  │
│  │  (timer, forms) │  │  (recharts)  │  │  (AI insights)    │  │
│  └────────┬────────┘  └──────┬───────┘  └─────────┬─────────┘  │
│           └──────────────────┼──────────────────────┘           │
│                         lib/api.ts                               │
└──────────────────────────────┬───────────────────────────────────┘
                          HTTP REST
                               │
┌──────────────────────────────▼───────────────────────────────────┐
│                        FASTAPI BACKEND                           │
│                                                                  │
│  ┌──────────┐ ┌──────────┐ ┌─────────┐ ┌────────────────────┐  │
│  │  /users  │ │/sessions │ │ /stats  │ │    /insights       │  │
│  └────┬─────┘ └────┬─────┘ └────┬────┘ └──────────┬─────────┘  │
│       │            │            │                  │             │
│  ┌────▼────────────▼────────────▼──────────────────▼──────────┐ │
│  │           Services: AuthService | AIInsightsService         │ │
│  └────────────────────────────┬────────────────────────────────┘ │
│                               │                                  │
│  ┌────────────────────────────▼────────────────────────────────┐ │
│  │              SQLAlchemy ORM                                 │ │
│  └────────────────────────────┬────────────────────────────────┘ │
└──────────────────────────────┼───────────────────────────────────┘
                               │
           ┌───────────────────▼───────────────────┐
           │  SQLite (dev) / PostgreSQL (prod)      │
           │  Tables: users, focus_sessions, tags   │
           └───────────────────────────────────────┘
```

## Component Breakdown

| Component | Tech | Responsibility |
|-----------|------|---------------|
| Frontend | Next.js 15, TypeScript, Tailwind | UI, routing, state |
| Charts | Recharts | Data visualization |
| Backend API | FastAPI 0.115 | REST endpoints, validation |
| Auth | python-jose (JWT) + passlib (bcrypt) | Stateless auth |
| ORM | SQLAlchemy 2.0 | Database abstraction |
| Database | SQLite/PostgreSQL | Persistence |
| AI Engine | Custom Python heuristics | Pattern analysis |
| Validation | Pydantic v2 | Input/output schemas |
| CI | GitHub Actions | Lint + test on push |
| Containerization | Docker + Compose | Dev & prod deployment |

## Data Models

### User
- id, username (unique), email (unique), hashed_password
- timezone, daily_goal_minutes, is_active

### FocusSession
- id, user_id (FK), title, description, session_type
- started_at, ended_at, planned/actual_duration_minutes
- focus_score (0-5), energy_level, mood_before, mood_after (1-5)
- productivity_rating (1-5), interruption_count
- tags (comma-sep), notes, ai_insight (generated text)

## Security Notes

- Passwords hashed with bcrypt (work factor 12)
- JWT tokens signed with HS256; SECRET_KEY must be changed in production
- All inputs validated via Pydantic before DB writes
- CORS restricted to frontend origins
- SQL injection prevented by SQLAlchemy parameterized queries
- No sensitive data logged (passwords, tokens)

## Scaling Considerations

- Swap SQLite → PostgreSQL via `DATABASE_URL` env var
- Add Redis for rate limiting (fastapi-limiter)
- Horizontal scaling: API is stateless (JWT), so multiple instances work behind a load balancer
- For LLM insights: add `OPENAI_API_KEY` or Ollama endpoint to `AIInsightsService.generate_session_insight()`
