import re
from html import unescape

from db.models import ProductKBCreate

_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
_META_DESCRIPTION_RE = re.compile(
    r"<meta[^>]+name=[\"']description[\"'][^>]+content=[\"'](.*?)[\"'][^>]*>",
    re.IGNORECASE | re.DOTALL,
)
_H1_RE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.IGNORECASE | re.DOTALL)
_TAG_RE = re.compile(r"<[^>]+>")
_WHITESPACE_RE = re.compile(r"\s+")


def extract_product_kb(html: str, url: str) -> ProductKBCreate:
    title = _clean_text(_first_match(_TITLE_RE, html))
    description = _clean_text(_first_match(_META_DESCRIPTION_RE, html))
    h1 = _clean_text(_first_match(_H1_RE, html))
    body_text = _clean_text(_TAG_RE.sub(" ", html))

    product_name = title or h1 or _name_from_url(url)
    primary_value_prop = description or h1 or _first_sentence(body_text) or "[VERIFY] Product value proposition requires review."

    return ProductKBCreate(
        product_url=url,
        product_name=product_name,
        value_props=[primary_value_prop],
        features=[],
        icp_description="[VERIFY] ICP requires founder review.",
        brand_voice="Clear, practical, B2B SaaS-oriented.",
        target_cta="[VERIFY] CTA requires founder review.",
    )


def product_kb_to_embedding_content(kb: ProductKBCreate) -> str:
    parts = [
        f"Product: {kb.product_name}",
        f"URL: {kb.product_url}" if kb.product_url else None,
        "Value props: " + "; ".join(kb.value_props) if kb.value_props else None,
        "Features: " + "; ".join(kb.features) if kb.features else None,
        f"ICP: {kb.icp_description}" if kb.icp_description else None,
        f"Brand voice: {kb.brand_voice}" if kb.brand_voice else None,
        f"CTA: {kb.target_cta}" if kb.target_cta else None,
    ]
    return "\n".join(part for part in parts if part)


def _first_match(pattern: re.Pattern[str], text: str) -> str:
    match = pattern.search(text)
    return match.group(1) if match else ""


def _clean_text(value: str) -> str:
    value = unescape(value or "")
    value = _TAG_RE.sub(" ", value)
    return _WHITESPACE_RE.sub(" ", value).strip()


def _first_sentence(value: str) -> str:
    if not value:
        return ""
    sentence = re.split(r"(?<=[.!?])\s+", value)[0]
    return sentence[:280].strip()


def _name_from_url(url: str) -> str:
    host = re.sub(r"^https?://", "", url).split("/")[0]
    host = host.removeprefix("www.")
    return host.split(".")[0].replace("-", " ").title()
