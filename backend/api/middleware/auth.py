from dataclasses import dataclass
from typing import Any

from fastapi import Header, HTTPException, Request, status

from config import get_settings


class JWTVerificationError(Exception):
    """Raised when a Supabase JWT cannot be verified."""


@dataclass(frozen=True)
class AuthenticatedUser:
    auth_user_id: str
    claims: dict[str, Any]


async def get_authenticated_user(
    request: Request,
    authorization: str | None = Header(default=None),
    x_dev_user_id: str | None = Header(default=None),
) -> AuthenticatedUser:
    settings = get_settings()

    if settings.local_dev_auth and x_dev_user_id:
        user = AuthenticatedUser(
            auth_user_id=x_dev_user_id,
            claims={"sub": x_dev_user_id, "role": "authenticated", "mode": "local_dev"},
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
        claims = verify_supabase_jwt(token)
    except JWTVerificationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Supabase access token",
        ) from exc

    subject = claims.get("sub")
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing subject",
        )

    user = AuthenticatedUser(auth_user_id=subject, claims=claims)
    request.state.authenticated_user = user
    return user


def verify_supabase_jwt(token: str) -> dict[str, Any]:
    """Verify a Supabase Auth access token using the project's JWT secret.

    Supabase signs standard access tokens with the project JWT secret. We keep
    this verifier small and explicit so every protected route can resolve the
    Supabase `auth.users.id` value from the token `sub` claim.
    """
    settings = get_settings()
    if not settings.supabase_jwt_secret:
        raise JWTVerificationError("SUPABASE_JWT_SECRET is required")

    try:
        import jwt
        from jwt import InvalidTokenError
    except ModuleNotFoundError as exc:
        raise JWTVerificationError("PyJWT is required for Supabase JWT verification") from exc

    try:
        return jwt.decode(
            token,
            settings.supabase_jwt_secret,
            algorithms=["HS256"],
            audience="authenticated",
            options={"verify_aud": False},
        )
    except InvalidTokenError as exc:
        raise JWTVerificationError("Unable to verify Supabase JWT") from exc
