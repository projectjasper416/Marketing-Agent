from pathlib import Path

SCHEMA = Path(__file__).parents[1] / "db" / "migrations" / "001_initial_schema.sql"


def test_schema_declares_required_extensions():
    sql = SCHEMA.read_text(encoding="utf-8")
    assert "CREATE EXTENSION IF NOT EXISTS pgcrypto" in sql
    assert "CREATE EXTENSION IF NOT EXISTS vector" in sql


def test_schema_declares_required_tables():
    sql = SCHEMA.read_text(encoding="utf-8")
    for table in [
        "tenants",
        "product_kb",
        "competitors",
        "content_items",
        "performance_metrics",
        "agent_runs",
        "kb_embeddings",
    ]:
        assert f"CREATE TABLE IF NOT EXISTS {table}" in sql


def test_schema_enables_rls_for_all_tenant_tables():
    sql = SCHEMA.read_text(encoding="utf-8")
    for table in [
        "tenants",
        "product_kb",
        "competitors",
        "content_items",
        "performance_metrics",
        "agent_runs",
        "kb_embeddings",
    ]:
        assert f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY" in sql


def test_schema_defines_tenant_isolation_policies():
    sql = SCHEMA.read_text(encoding="utf-8")
    assert "current_setting('app.tenant_id', true)" in sql
    for table in [
        "product_kb",
        "competitors",
        "content_items",
        "performance_metrics",
        "agent_runs",
        "kb_embeddings",
    ]:
        assert f"tenant_isolation_{table}" in sql
        assert f"ON {table}" in sql
