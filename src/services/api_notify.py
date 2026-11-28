"""Fire-and-forget POSTs from worker processes to the API's SSE notify endpoints."""

from __future__ import annotations

import json
import urllib.request

from src.utils.env_vars import get_str_env


def api_base_url() -> str:
    """The API base URL, read when called so a later-loaded env file still applies."""
    return get_str_env("API_BASE_URL", "http://localhost:8000/api/v1")


def post_to_api(path: str, payload: dict) -> None:
    url = f"{api_base_url()}{path}"
    if not url.startswith(("http://", "https://")):
        return
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    urllib.request.urlopen(req, timeout=2)  # nosec B310
