from dataclasses import dataclass
from uuid import NAMESPACE_URL, uuid5

from fastapi import Depends, Request

from api.middleware.auth import AuthenticatedUser, get_authenticated_user


@dataclass(frozen=True)
class TenantContext:
    tenant_id: str
    auth_user_id: str


async def get_or_create_tenant_id(auth_user_id: str) -> str:
    """Resolve tenant id for a Supabase Auth user.

    Epic 1 local-dev path uses a stable UUID derived from the Supabase
    `auth.users.id` value so route tests do not require a live database.
    Repository-backed get/create will replace this once tenant persistence is
    wired to Supabase Postgres.
    """
    return str(uuid5(NAMESPACE_URL, f"marketingagent:tenant:{auth_user_id}"))


async def get_tenant_context(
    request: Request,
    user: AuthenticatedUser = Depends(get_authenticated_user),
) -> TenantContext:
    tenant_id = await get_or_create_tenant_id(user.auth_user_id)
    context = TenantContext(tenant_id=tenant_id, auth_user_id=user.auth_user_id)
    request.state.tenant = context
    return context
