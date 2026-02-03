# Trade Intelligence & Compliance Platform (MVP)

FastAPI backend for trade challenges, compliance checklists, cost impact simulation, and risk dashboards (UK/EU focus).

## Stack
- FastAPI (async) + Pydantic v2
- SQLAlchemy 2.0 (async) + Alembic
- PostgreSQL
- Celery + Redis for periodic alert generation
- JWT auth + RBAC (admin, analyst, company_user)

## Folder Structure
- `app/` application code
- `alembic/` migrations
- `scripts/` utilities (seed)
- `docker-compose.yml` postgres + redis

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

TLS termination is handled by Nginx. Place your certs at `certs/tls.crt` and `certs/tls.key`.

Start dependencies and API (builds FastAPI container on port 8080):
```bash
docker-compose up -d
```

Run migrations:
```bash
alembic upgrade head
```

Seed demo data:
```bash
python scripts/seed.py
```

API is available at https://localhost (TLS via Nginx).

Celery worker + beat are included as compose services.

## Notes
- Tag filters use PostgreSQL array overlap queries.
- Cost driver values are treated as decimal factors (e.g., `0.05` = 5%).
- Alerts are created periodically based on subscriptions and unalerted challenges.

## API Highlights
- `POST /auth/register` (admin only)
- `POST /auth/login`
- `GET /challenges?region=EU&category=sanctions&min_severity=70`
- `POST /compliance/generate`
- `POST /cost-impact/simulate`
- `GET /dashboard/summary`
