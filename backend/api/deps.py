from fastapi import Depends

from api.middleware.tenant import TenantContext, get_tenant_context


def require_tenant_context(
    tenant: TenantContext = Depends(get_tenant_context),
) -> TenantContext:
    return tenant
