import pytest

from agents.tools.crawler import validate_crawl_url
from services.kb_extraction import extract_product_kb, product_kb_to_embedding_content


def test_extract_product_name_from_title():
    kb = extract_product_kb(
        """
        <html><head>
          <title>Acme AI</title>
          <meta name="description" content="Automate revenue workflows for lean B2B SaaS teams.">
        </head><body><h1>Grow faster</h1></body></html>
        """,
        "https://acme.example",
    )

    assert kb.product_name == "Acme AI"
    assert kb.value_props == ["Automate revenue workflows for lean B2B SaaS teams."]


def test_extract_value_prop_from_h1_when_description_missing():
    kb = extract_product_kb(
        "<html><head><title>Acme AI</title></head><body><h1>Turn support tickets into insights</h1></body></html>",
        "https://acme.example",
    )

    assert kb.value_props == ["Turn support tickets into insights"]


def test_extract_product_name_from_url_when_title_missing():
    kb = extract_product_kb("<html><body>No title here.</body></html>", "https://example-saas.com")

    assert kb.product_name == "Example Saas"


def test_embedding_content_contains_review_fields():
    kb = extract_product_kb("<title>Acme AI</title>", "https://acme.example")

    content = product_kb_to_embedding_content(kb)

    assert "Product: Acme AI" in content
    assert "Brand voice:" in content
    assert "CTA:" in content


def test_validate_crawl_url_rejects_non_http_url():
    with pytest.raises(ValueError, match="http"):
        validate_crawl_url("file:///etc/passwd")
