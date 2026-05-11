from datetime import date, datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class ProductKBCreate(BaseModel):
    product_url: HttpUrl | None = None
    product_name: str
    value_props: list[str] = Field(default_factory=list)
    features: list[str] = Field(default_factory=list)
    icp_description: str | None = None
    brand_voice: str | None = None
    target_cta: str | None = None


class ProductKBRead(ProductKBCreate):
    id: UUID | str
    tenant_id: UUID | str
    version: int = 1
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CompetitorCreate(BaseModel):
    url: HttpUrl
    name: str | None = None


class AgentRunCreate(BaseModel):
    run_type: str
    status: str = "running"
    output_summary: dict[str, Any] | None = None
    error_message: str | None = None


class PerformanceMetricCreate(BaseModel):
    metric_date: date
    source: str
    metric_name: str
    metric_value: float | None = None
