from datetime import UTC, datetime
from urllib.parse import urlparse

import httpx
from pydantic import BaseModel


class CrawlResult(BaseModel):
    url: str
    html: str
    crawled_at: str


def validate_crawl_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Only absolute http(s) URLs can be crawled")


async def crawl_url(url: str) -> dict[str, str]:
    validate_crawl_url(url)
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        response = await client.get(
            url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; MarketingAgent/1.0)"},
        )
        response.raise_for_status()
    result = CrawlResult(
        url=str(response.url),
        html=response.text,
        crawled_at=datetime.now(UTC).isoformat(),
    )
    return result.model_dump()
