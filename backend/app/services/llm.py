"""GLM (Zhipu) LLM integration via the Anthropic-compatible Z.ai endpoint.

We use Z.ai's Anthropic Messages API (``https://api.z.ai/api/anthropic``) rather
than the OpenAI-compatible path, because the two paths are billed separately and
the Anthropic path is the one with an active quota (the same path Claude Code
uses). Calls are made with ``httpx`` directly, so no heavyweight SDK is needed.
"""
from __future__ import annotations

import json
import logging
import re
import time

import httpx

from ..config import get_settings
from ..schemas import Material

logger = logging.getLogger(__name__)

_DEFAULT_BASE_URL = "https://api.z.ai/api/anthropic"
_ANTHROPIC_VERSION = "2023-06-01"
_MAX_RETRIES = 3
_RETRY_BACKOFF = 1.5  # seconds, grows per attempt

_SYSTEM_PROMPT = (
    "You are an expert procurement analyst. Given the text of a document, "
    "extract every distinct material, component, or part that should appear on a "
    "Bill of Materials. For each item return: "
    "name (material/part name), specification (grade, model, size, dimension, "
    "standard, etc. as available), quantity (numeric; 0 if unknown), and unit "
    "(pcs, kg, m, set, ...). Ignore page headers/footers and non-material prose. "
    "Respond with ONLY a minified JSON object, no prose, of the form "
    '{"materials": [{"name": "...", "specification": "...", "quantity": 0, "unit": "..."}]}.'
)


def extract_materials(text: str) -> list[Material]:
    """Call GLM to turn raw PDF text into a structured list of materials."""
    settings = get_settings()
    if not settings.glm_api_key:
        raise RuntimeError("GLM_API_KEY is not configured.")

    base_url = (settings.glm_base_url or _DEFAULT_BASE_URL).rstrip("/")
    url = f"{base_url}/v1/messages"
    headers = {
        "Authorization": f"Bearer {settings.glm_api_key}",
        "anthropic-version": _ANTHROPIC_VERSION,
        "content-type": "application/json",
    }
    # Truncate to keep within typical context limits.
    prompt = text[:24000]
    body = {
        "model": settings.glm_model,
        "max_tokens": 4096,
        "system": _SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
    }

    data = _call_with_retry(lambda: _post(url, headers, body))
    raw = _extract_text(data)

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        # Model occasionally wraps JSON in prose — salvage the first object.
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            logger.warning("GLM returned non-JSON content: %s", raw[:500])
            return []
        try:
            parsed = json.loads(match.group(0))
        except json.JSONDecodeError:
            logger.warning("GLM returned unparseable content: %s", raw[:500])
            return []

    items = parsed.get("materials", []) if isinstance(parsed, dict) else []
    materials: list[Material] = []
    for item in items:
        if not isinstance(item, dict) or not item.get("name"):
            continue
        materials.append(
            Material(
                name=str(item.get("name", "")).strip(),
                specification=str(item.get("specification", "") or "").strip(),
                quantity=_to_float(item.get("quantity")),
                unit=str(item.get("unit", "") or "").strip(),
            )
        )
    return materials


def _post(url: str, headers: dict, body: dict) -> dict:
    with httpx.Client(timeout=120.0) as client:
        resp = client.post(url, headers=headers, json=body)
    if resp.status_code >= 400:
        raise _StatusError(resp.status_code, resp.text)
    return resp.json()


def _extract_text(data: dict) -> str:
    content = data.get("content") or []
    if isinstance(content, list):
        return "".join(
            block.get("text", "") for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )
    if isinstance(content, str):
        return content
    return ""


def _to_float(value) -> float:
    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return 0.0


class _StatusError(Exception):
    def __init__(self, status: int, body: str) -> None:
        super().__init__(f"HTTP {status}: {body[:200]}")
        self.status = status
        self.body = body


def _map_status_error(exc: _StatusError) -> RuntimeError:
    status = exc.status
    if status == 401:
        return RuntimeError("GLM API rejected the key (GLM_API_KEY is invalid or unauthorized).")
    if status == 404:
        return RuntimeError(
            f"GLM model '{get_settings().glm_model}' was not found "
            "(check GLM_MODEL in .env)."
        )
    if status == 429:
        return RuntimeError(
            "GLM API rate limit or quota reached. Wait a moment and retry; if it "
            "persists, the Z.ai account needs quota on this endpoint."
        )
    return RuntimeError(f"GLM API error ({status}): {exc.body[:200]}")


def _call_with_retry(call):
    """Run the GLM call, retrying transient transport / rate-limit errors."""
    last_exc = None
    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            return call()
        except _StatusError as exc:
            if exc.status in (429, 500, 502, 503, 504) and attempt < _MAX_RETRIES:
                logger.info("GLM status %s, retrying (%d/%d)", exc.status, attempt, _MAX_RETRIES)
                time.sleep(_RETRY_BACKOFF * attempt)
                continue
            raise _map_status_error(exc) from exc
        except httpx.TransportError as exc:
            last_exc = exc
            if attempt < _MAX_RETRIES:
                logger.info("GLM connection error, retrying (%d/%d): %s", attempt, _MAX_RETRIES, exc)
                time.sleep(_RETRY_BACKOFF * attempt)
                continue
    raise RuntimeError(
        "Could not reach the GLM API after several attempts. "
        "Check your internet connection / proxy and the GLM_BASE_URL, then retry."
    ) from last_exc
