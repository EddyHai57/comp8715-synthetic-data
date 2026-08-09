"""Provider transport with secret-safe structured outcomes."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import requests


class DeepSeekProvider:
    """Minimal DeepSeek chat-completions adapter; it logs neither keys nor payloads."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = "https://api.deepseek.com",
        timeout_seconds: float = 60.0,
        post: Callable[..., Any] = requests.post,
    ) -> None:
        if not api_key:
            raise ValueError("DeepSeek API key is required")
        self._api_key = api_key
        self._url = f"{base_url.rstrip('/')}/chat/completions"
        self._timeout_seconds = timeout_seconds
        self._post = post

    def generate(self, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            response = self._post(
                self._url,
                headers={"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"},
                json=payload,
                timeout=self._timeout_seconds,
            )
        except requests.RequestException:
            return {"ok": False, "error_type": "transport_error"}
        if response.status_code != 200:
            return {"ok": False, "error_type": f"http_status_{response.status_code}"}
        try:
            content = response.json()["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError, ValueError):
            return {"ok": False, "error_type": "invalid_provider_response"}
        if not isinstance(content, str):
            return {"ok": False, "error_type": "invalid_provider_response"}
        return {"ok": True, "content": content}
