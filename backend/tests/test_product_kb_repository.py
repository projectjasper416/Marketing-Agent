import pytest
from pydantic import ValidationError

from config import get_settings
from db.models import AgentRunCreate, CompetitorCreate, ProductKBCreate
from db.repositories import product_kb


def test_product_kb_create_validates_required_product_name():
    payload = ProductKBCreate(
        product_url="https://example.com",
        product_name="Example SaaS",
        value_props=["Save time"],
        features=["Automation"],
    )

    assert str(payload.product_url) == "https://example.com/"
    assert payload.product_name == "Example SaaS"


def test_product_kb_create_rejects_invalid_url():
    with pytest.raises(ValidationError):
        ProductKBCreate(product_url="not-a-url", product_name="Bad URL")


def test_competitor_create_requires_http_url():
    competitor = CompetitorCreate(url="https://competitor.example", name="Competitor")
    assert str(competitor.url) == "https://competitor.example/"


def test_agent_run_create_defaults_to_running():
    run = AgentRunCreate(run_type="research")
    assert run.status == "running"


@pytest.mark.asyncio
async def test_product_kb_memory_repository_is_tenant_isolated(monkeypatch):
    monkeypatch.setenv("LOCAL_DEV_AUTH", "true")
    get_settings.cache_clear()
    product_kb.clear_memory_store()

    first = await product_kb.create_product_kb(
        "tenant-a",
        ProductKBCreate(product_name="Tenant A", value_props=["A"]),
    )
    await product_kb.create_product_kb(
        "tenant-b",
        ProductKBCreate(product_name="Tenant B", value_props=["B"]),
    )

    latest_a = await product_kb.get_latest_product_kb("tenant-a")

    assert latest_a is not None
    assert latest_a.id == first.id
    assert latest_a.product_name == "Tenant A"


@pytest.mark.asyncio
async def test_kb_embedding_stub_memory_repository(monkeypatch):
    monkeypatch.setenv("LOCAL_DEV_AUTH", "true")
    get_settings.cache_clear()
    product_kb.clear_memory_store()

    record = await product_kb.create_kb_embedding_stub(
        tenant_id="tenant-a",
        content="Product KB content",
        metadata={"source": "test"},
    )

    assert record["tenant_id"] == "tenant-a"
    assert record["content"] == "Product KB content"
    assert record["metadata"] == {"source": "test"}
