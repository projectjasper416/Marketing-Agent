from fastapi.testclient import TestClient

from config import get_settings
from main import app


def test_missing_auth_returns_401_when_local_dev_disabled(monkeypatch):
    monkeypatch.setenv("LOCAL_DEV_AUTH", "false")
    get_settings.cache_clear()
    client = TestClient(app)

    response = client.get("/api/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Missing bearer token"


def test_dev_user_header_resolves_tenant_context(monkeypatch):
    monkeypatch.setenv("LOCAL_DEV_AUTH", "true")
    get_settings.cache_clear()
    client = TestClient(app)

    response = client.get("/api/me", headers={"X-Dev-User-Id": "local-vinay"})

    assert response.status_code == 200
    body = response.json()
    assert body["auth_user_id"] == "local-vinay"
    assert body["tenant_id"]


def test_dev_tenant_id_is_stable(monkeypatch):
    monkeypatch.setenv("LOCAL_DEV_AUTH", "true")
    get_settings.cache_clear()
    client = TestClient(app)

    first = client.get("/api/me", headers={"X-Dev-User-Id": "local-vinay"}).json()
    second = client.get("/api/me", headers={"X-Dev-User-Id": "local-vinay"}).json()

    assert first["tenant_id"] == second["tenant_id"]


def test_supabase_jwt_resolves_user(monkeypatch):
    import jwt

    monkeypatch.setenv("LOCAL_DEV_AUTH", "false")
    monkeypatch.setenv("SUPABASE_JWT_SECRET", "test-supabase-jwt-secret-at-least-32-bytes")
    get_settings.cache_clear()
    token = jwt.encode(
        {"sub": "00000000-0000-0000-0000-000000000123", "role": "authenticated"},
        "test-supabase-jwt-secret-at-least-32-bytes",
        algorithm="HS256",
    )
    client = TestClient(app)

    response = client.get("/api/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    body = response.json()
    assert body["auth_user_id"] == "00000000-0000-0000-0000-000000000123"
    assert body["tenant_id"]
