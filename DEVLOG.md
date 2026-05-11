# MarketingAgent DEVLOG

Running implementation log for MarketingAgent. Every completed task must append an entry using the standard format.

## 2026-05-11 — Preflight Repo Inspection

**Built:** Confirmed no existing `marketingagent/` repo in the workspace and initialized a new git repository at `/home/vinclaw/.hermes/workspace/marketingagent`.
**Verified:** Ran workspace search for existing `marketingagent` directories and `git init` completed successfully.
**Worked:** Clean start; no existing work to preserve.
**Broke:** Nothing.
**Assumptions:** Project should live under `/home/vinclaw/.hermes/workspace/marketingagent`.
**Next:** Scaffold root project files.
**Flag for Vinay:** None.

## 2026-05-11 — Root Project Scaffold

**Built:** Added README, DEVLOG, `.gitignore`, `.env.example`, and Epic 1 spec placeholder.
**Verified:** Root files exist and are ready for the next task.
**Worked:** Basic project metadata and guardrails are in place.
**Broke:** Initial commit failed because git identity was not configured; fixed by setting repo-local `user.name` and `user.email`.
**Assumptions:** Local dev auth can be represented by `LOCAL_DEV_AUTH=true` in `.env.example`, but must remain documented as local-only.
**Next:** Add Docker Compose for local Postgres and Redis.
**Flag for Vinay:** None.

## 2026-05-11 — Local Postgres and Redis Services

**Built:** Added Docker Compose services for `pgvector/pgvector:pg16` Postgres and `redis:7-alpine`, with health checks and named Postgres volume.
**Verified:** Docker is not installed in this environment, so `docker compose` could not run. Verified the YAML parses successfully with Python and contains the `postgres` and `redis` services.
**Worked:** The service layout matches the Epic 1 local infrastructure requirement.
**Broke:** Nothing.
**Assumptions:** Local Postgres can expose port 5432 and Redis can expose port 6379 on this machine.
**Next:** Scaffold the FastAPI backend.
**Flag for Vinay:** None.

## 2026-05-11 — FastAPI Backend Scaffold

**Built:** Added backend `pyproject.toml`, FastAPI app entrypoint, package directories, and a health-check test.
**Verified:** Backend pytest suite passes with the `/health` endpoint returning `{ "status": "ok" }`. Local tool Python is 3.11.15, while project metadata requires Python 3.12 for target runtime.
**Worked:** Minimal API scaffold is ready for database/auth work.
**Broke:** Nothing.
**Assumptions:** Backend tests run from the `backend/` directory with `pythonpath = ["."]` in pytest config.
**Next:** Add initial database schema and RLS migration.
**Flag for Vinay:** None.

## 2026-05-11 — Initial Database Schema and RLS

**Built:** Added SQL migration for required tables, `pgcrypto`, `vector`, RLS enablement, and tenant-isolation policies using `app.tenant_id`; added a small async migration runner and schema tests.
**Verified:** Schema file tests pass. Docker is unavailable in this environment, so live Postgres migration execution is deferred until Docker/local Postgres is available.
**Worked:** The migration preserves the MVP schema while adding RLS coverage for `kb_embeddings`.
**Broke:** Live DB migration could not be run because Docker is not installed here.
**Assumptions:** Application DB code will set transaction-local `app.tenant_id` before tenant-scoped queries.
**Next:** Add backend settings and database connection utilities.
**Flag for Vinay:** Local environment needs Docker or another Postgres instance for live migration verification.

## 2026-05-11 — Backend Settings and DB Utilities

**Built:** Added Pydantic settings, cached settings access, asyncpg pool lifecycle helpers, and transaction-local tenant context helpers for RLS.
**Verified:** Config and Postgres utility unit tests pass.
**Worked:** DB utility layer now has an explicit `set_config('app.tenant_id', ..., true)` path for tenant-scoped transactions.
**Broke:** Nothing.
**Assumptions:** Repositories will use `tenant_connection()` or equivalent before tenant-scoped queries.
**Next:** Add Clerk-compatible auth and tenant middleware.
**Flag for Vinay:** None.

## 2026-05-11 — Supabase Backend and Auth Pivot

**Built:** Replaced Clerk-oriented auth/config with Supabase Auth JWT verification, renamed authenticated user context to `auth_user_id`, updated tenant schema to reference Supabase `auth.users.id`, and updated docs/env examples.
**Verified:** Supabase JWT route test and full backend test suite pass.
**Worked:** Supabase is now the backend contract for auth and Postgres database while preserving local-dev auth for tests.
**Broke:** Initial push/auth had already been resolved; no implementation breakage in this change.
**Assumptions:** API routes verify Supabase access tokens using `SUPABASE_JWT_SECRET`; direct Supabase client usage can be added when onboarding routes are implemented.
**Next:** Continue Epic 1 from onboarding API routes.
**Flag for Vinay:** None.

## 2026-05-11 — Clerk-Compatible Auth and Tenant Context

**Built:** Added Clerk JWT verification path, local-dev auth via `X-Dev-User-Id`, tenant context dependency, and protected `/api/me` route.
**Verified:** Auth middleware tests pass for missing auth, local-dev user resolution, and stable tenant id generation; full backend test suite passes.
**Worked:** Local dev path is explicit and production path requires a bearer token.
**Broke:** `python-jose` is not installed in the current tool environment, causing test collection to fail when imported at module load. Fixed by importing `python-jose` lazily only inside the production JWT verification function; local-dev auth tests no longer require production JWT dependencies.
**Assumptions:** Until the tenant repository is added, Epic 1 local-dev tenant ids use a stable UUID derived from `clerk_user_id`; DB-backed get/create will replace this for real persistence.
**Next:** Add Product KB models and repository.
**Flag for Vinay:** None.

## 2026-05-11 — Product KB Models and Repository

**Built:** Added Pydantic models for Product KB, competitors, agent runs, and performance metrics; added Product KB repository functions for create/latest lookup and embedding stubs.
**Verified:** Product KB model/repository tests pass; full backend test suite passes.
**Worked:** Repository methods preserve tenant filtering and have a local-dev memory store for tests when no DB pool is initialized.
**Broke:** Nothing.
**Assumptions:** The local-dev memory store is allowed only when `LOCAL_DEV_AUTH=true`; production paths without an initialized DB pool raise instead of silently falling back.
**Next:** Build onboarding crawl and KB extraction service.
**Flag for Vinay:** None.

## 2026-05-11 — Onboarding Crawl and KB Extraction

**Built:** Added safe HTTP(S) crawler, deterministic HTML-to-Product-KB extraction, and Product KB embedding-content serialization.
**Verified:** KB extraction tests pass; full backend test suite passes.
**Worked:** Extraction uses title/meta description/H1 fallbacks and marks ICP/CTA as `[VERIFY]` for founder review.
**Broke:** Nothing.
**Assumptions:** Epic 1 extraction is deterministic and non-LLM; richer AI extraction belongs later once credentials and UX are ready.
**Next:** Add onboarding API routes.
**Flag for Vinay:** None.
