"""Tavily web search to find price + supplier for a material."""
from __future__ import annotations

import logging
import re
from typing import Optional

import httpx

from ..config import get_settings

logger = logging.getLogger(__name__)

_ENDPOINT = "https://api.tavily.com/search"

# Match common price patterns: $10.00, 10.50 USD, RM 25, 1,200.00, etc.
_PRICE_RE = re.compile(
    r"(?:USD\s?|US\$|\$|€|£|RM|R\$|¥)?\s?\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,4})\s?(?:USD|/?(?:pc|pcs|piece|kg|m|set|unit))?",
    re.IGNORECASE,
)


def lookup_price(name: str, specification: str) -> dict:
    """Search the web for a material's price and supplier.

    Returns a dict with optional keys: price, supplier, source_url.
    Never raises — a failed search just yields empty fields.
    """
    settings = get_settings()
    if not settings.tavily_api_key:
        logger.warning("TAVILY_API_KEY missing; skipping web search.")
        return {}

    query = f"{name} {specification}".strip()
    query = f"{query} price supplier buy" if query else f"{name} price supplier buy"

    payload = {
        "api_key": settings.tavily_api_key,
        "query": query,
        "search_depth": "advanced",
        "include_answer": True,
        "max_results": 5,
    }

    try:
        resp = httpx.post(_ENDPOINT, json=payload, timeout=30.0)
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:  # noqa: BLE001 — network/HTTP errors are non-fatal here
        logger.info("Tavily search failed for %r: %s", query, exc)
        return {}

    answer = (data.get("answer") or "").strip()
    results = data.get("results") or []
    haystack = answer + "\n" + "\n".join(
        (r.get("content") or "") for r in results
    )

    price = _find_price(haystack)
    supplier = _find_supplier(answer, results)
    source_url = results[0].get("url") if results else None

    result: dict = {}
    if price:
        result["price"] = price
    if supplier:
        result["supplier"] = supplier
    if source_url:
        result["source_url"] = source_url
    return result


def _find_price(text: str) -> Optional[str]:
    match = _PRICE_RE.search(text)
    if match:
        return match.group(0).strip()
    return None


def _find_supplier(answer: str, results: list[dict]) -> Optional[str]:
    """Best-effort supplier name: prefer a domain from the top result's URL."""
    for r in results:
        url = r.get("url") or ""
        if url:
            domain = re.sub(r"^https?://(www\\.)?", "", url).split("/")[0]
            return domain
    return None
