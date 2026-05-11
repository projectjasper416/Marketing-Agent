import json
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from config import get_settings
from db.models import ProductKBCreate, ProductKBRead
from db.postgres import tenant_connection

_MEMORY_PRODUCT_KB: list[ProductKBRead] = []
_MEMORY_EMBEDDINGS: list[dict[str, Any]] = []


async def create_product_kb(tenant_id: str, payload: ProductKBCreate) -> ProductKBRead:
    try:
        async with tenant_connection(tenant_id) as connection:
            row = await connection.fetchrow(
                """
                INSERT INTO product_kb (
                  tenant_id, product_url, product_name, value_props, features,
                  icp_description, brand_voice, target_cta
                )
                VALUES ($1, $2, $3, $4::jsonb, $5::jsonb, $6, $7, $8)
                RETURNING id, tenant_id, version, product_url, product_name,
                  value_props, features, icp_description, brand_voice, target_cta, created_at
                """,
                tenant_id,
                str(payload.product_url) if payload.product_url else None,
                payload.product_name,
                json.dumps(payload.value_props),
                json.dumps(payload.features),
                payload.icp_description,
                payload.brand_voice,
                payload.target_cta,
            )
            return _product_kb_from_row(row)
    except RuntimeError:
        if not get_settings().local_dev_auth:
            raise
        return _create_product_kb_memory(tenant_id, payload)


async def get_latest_product_kb(tenant_id: str) -> ProductKBRead | None:
    try:
        async with tenant_connection(tenant_id) as connection:
            row = await connection.fetchrow(
                """
                SELECT id, tenant_id, version, product_url, product_name,
                  value_props, features, icp_description, brand_voice, target_cta, created_at
                FROM product_kb
                WHERE tenant_id = $1
                ORDER BY created_at DESC
                LIMIT 1
                """,
                tenant_id,
            )
            return _product_kb_from_row(row) if row else None
    except RuntimeError:
        if not get_settings().local_dev_auth:
            raise
        tenant_items = [item for item in _MEMORY_PRODUCT_KB if str(item.tenant_id) == tenant_id]
        return tenant_items[-1] if tenant_items else None


async def create_kb_embedding_stub(
    tenant_id: str,
    content: str,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    try:
        async with tenant_connection(tenant_id) as connection:
            row = await connection.fetchrow(
                """
                INSERT INTO kb_embeddings (tenant_id, content, embedding, metadata)
                VALUES ($1, $2, NULL, $3::jsonb)
                RETURNING id, tenant_id, content, metadata
                """,
                tenant_id,
                content,
                metadata or {},
            )
            return dict(row)
    except RuntimeError:
        if not get_settings().local_dev_auth:
            raise
        record = {
            "id": str(uuid4()),
            "tenant_id": tenant_id,
            "content": content,
            "metadata": metadata or {},
        }
        _MEMORY_EMBEDDINGS.append(record)
        return record


def _create_product_kb_memory(tenant_id: str, payload: ProductKBCreate) -> ProductKBRead:
    record = ProductKBRead(
        id=str(uuid4()),
        tenant_id=tenant_id,
        version=1,
        product_url=payload.product_url,
        product_name=payload.product_name,
        value_props=payload.value_props,
        features=payload.features,
        icp_description=payload.icp_description,
        brand_voice=payload.brand_voice,
        target_cta=payload.target_cta,
        created_at=datetime.now(UTC),
    )
    _MEMORY_PRODUCT_KB.append(record)
    return record


def _product_kb_from_row(row: Any) -> ProductKBRead:
    data = dict(row)
    return ProductKBRead(**data)


def clear_memory_store() -> None:
    _MEMORY_PRODUCT_KB.clear()
    _MEMORY_EMBEDDINGS.clear()
