# ─── Stage 1: Build Next.js frontend ─────────────────────────────────────────
FROM node:22-alpine AS frontend-builder
WORKDIR /app/frontend
COPY src/frontend/package.json ./
RUN npm install --frozen-lockfile
COPY src/frontend/ .
ARG NEXT_PUBLIC_API_URL=http://localhost:8000
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL
RUN npm run build

# ─── Stage 2: Python backend ─────────────────────────────────────────────────
FROM python:3.12-slim AS backend
WORKDIR /app

# Install deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source
COPY src/backend/ ./src/backend/
COPY --from=frontend-builder /app/frontend/.next/standalone ./frontend-standalone/ 2>/dev/null || true
COPY --from=frontend-builder /app/frontend/.next/static ./static/ 2>/dev/null || true

# Create data dir
RUN mkdir -p /data

ENV DATABASE_URL=sqlite:////data/flowstate.db
ENV SECRET_KEY=change-in-production
ENV PORT=8000

EXPOSE 8000 3000

# Run backend
CMD ["python", "-m", "uvicorn", "src.backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
