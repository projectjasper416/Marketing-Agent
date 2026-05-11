from config import Settings, get_settings


def test_settings_load_defaults():
    settings = Settings()
    assert settings.database_url == "postgresql://postgres:postgres@localhost:5432/marketingagent"
    assert settings.redis_url == "redis://localhost:6379/0"
    assert settings.supabase_url == "http://localhost:54321"
    assert settings.local_dev_auth is False


def test_settings_read_environment_overrides(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://example/test")
    monkeypatch.setenv("LOCAL_DEV_AUTH", "true")

    settings = Settings()

    assert settings.database_url == "postgresql://example/test"
    assert settings.local_dev_auth is True


def test_get_settings_is_cached():
    get_settings.cache_clear()
    first = get_settings()
    second = get_settings()
    assert first is second
