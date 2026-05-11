from fastapi import Depends, FastAPI

from api.deps import require_tenant_context
from api.middleware.tenant import TenantContext

app = FastAPI(title="MarketingAgent API")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/me")
async def read_me(tenant: TenantContext = Depends(require_tenant_context)) -> dict[str, str]:
    return {
        "tenant_id": tenant.tenant_id,
        "clerk_user_id": tenant.clerk_user_id,
    }
