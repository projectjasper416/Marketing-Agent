# MarketingAgent

MarketingAgent is a 24x7 autonomous marketing co-pilot for B2B SaaS founders.

## Epic 1 Scope

Epic 1 builds the local foundation only:

- local Postgres + Redis
- FastAPI backend skeleton
- required database schema and RLS
- Supabase Auth tenant middleware
- onboarding KB extraction/storage
- LangGraph stub graph
- manual research trigger that logs to `agent_runs`
- basic Next.js onboarding/dashboard UI

Do not start Epic 2 features until Vinay approves the Epic 1 STOP checkpoint.

## Local Setup

Copy environment template and fill Supabase values from your Supabase project settings:

```bash
cp .env.example .env
# set SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_SERVICE_ROLE_KEY, SUPABASE_JWT_SECRET
```

Start local infrastructure:

```bash
docker compose up -d postgres redis
docker compose ps
```

Install and test the backend:

```bash
cd backend
python -m pip install -e .
python -m pytest -q
```

Run database migrations after local Postgres is running:

```bash
cd backend
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/marketingagent python db/migrate.py
```

Frontend setup commands will be added as the implementation progresses.

## Verification

Epic 1 will be considered complete only when:

```bash
./scripts/verify-epic-1.sh
```

passes and the local onboarding → KB save → run research flow is manually verified.
