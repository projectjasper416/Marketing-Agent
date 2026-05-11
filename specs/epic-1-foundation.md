# Epic 1 — Foundation Spec

## Goal

Build the local MVP foundation for MarketingAgent without starting Epic 2 content-engine functionality.

## Acceptance Criteria

- Local repo runs with Docker Compose.
- Postgres has required schema, pgcrypto/vector extensions, RLS enabled, and tenant policies.
- Backend health route works.
- Clerk-compatible middleware resolves tenant context.
- Onboarding flow accepts a product URL, extracts/stores Product KB, and creates an embedding record or documented local stub.
- Frontend onboarding screen can submit/review KB.
- LangGraph stub graph exists.
- Manual research trigger creates an `agent_runs` row.
- `DEVLOG.md` documents each completed task.

## STOP Checkpoint

Epic 2 must not start until Vinay reviews the Epic 1 checkpoint package and explicitly approves continuation.
