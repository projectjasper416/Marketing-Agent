from dataclasses import dataclass
from typing import Any

import httpx
from fastapi import Header, HTTPException, Request, status

from config import get_settings


class JWTVerificationError(Exception):
    """Raised when a Clerk JWT cannot be verified."""


@dataclass(frozen=True)
class AuthenticatedUser:
    clerk_user_id: str
    claims: dict[str, Any]


async def get_authenticated_user(
    request: Request,
    authorization: str | None = Header(default=None),
    x_dev_user_id: str | None = Header(default=None),
) -> AuthenticatedUser:
    settings = get_settings()

    if settings.local_dev_auth and x_dev_user_id:
        user = AuthenticatedUser(
            clerk_user_id=x_dev_user_id,
            claims={"sub": x_dev_user_id, "mode": "local_dev"},
        )
        request.state.authenticated_user = user
        return user

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token",
        )

    token = authorization.removeprefix("Bearer ").strip()
    try:
        claims = await verify_clerk_jwt(token)
    except JWTVerificationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid bearer token",
        ) from exc

    subject = claims.get("sub")
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing subject",
        )

    user = AuthenticatedUser(clerk_user_id=subject, claims=claims)
    request.state.authenticated_user = user
    return user


async def verify_clerk_jwt(token: str) -> dict[str, Any]:
    try:
        from jose import JWTError, jwt
    except ModuleNotFoundError as exc:
        raise JWTVerificationError("python-jose is required for Clerk JWT verification") from exc

    settings = get_settings()
    try:
        unverified_header = jwt.get_unverified_header(token)
        kid = unverified_header.get("kid")
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(settings.clerk_jwks_url)
            response.raise_for_status()
            jwks = response.json()

        key = next((candidate for candidate in jwks.get("keys", []) if candidate.get("kid") == kid), None)
        if key is None:
            raise JWTVerificationError("No matching JWKS key")

        return jwt.decode(
            token,
            key,
            algorithms=[unverified_header.get("alg", "RS256")],
            issuer=settings.clerk_issuer,
            options={"verify_aud": False},
        )
    except (JWTError, httpx.HTTPError) as exc:
        raise JWTVerificationError("Unable to verify Clerk JWT") from exc
