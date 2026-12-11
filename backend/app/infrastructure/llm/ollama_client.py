from __future__ import annotations

from typing import Any

import requests

from backend.app.core.config import settings


class OllamaClient:
    """Small, injectable Ollama HTTP client for local model serving."""

    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        timeout: float | None = None,
        session: requests.Session | None = None,
    ) -> None:
        resolved_base_url = base_url or settings.OLLAMA_BASE_URL
        resolved_model = model or settings.OLLAMA_MODEL
        resolved_timeout = timeout if timeout is not None else settings.OLLAMA_TIMEOUT
        if not resolved_base_url.strip() or not resolved_model.strip():
            raise ValueError("Ollama URL ve model adı boş olamaz.")
        self.base_url = resolved_base_url.rstrip("/")
        self.model = resolved_model
        self.timeout = resolved_timeout
        self.session = session or requests.Session()

    def generate(self, prompt: str, *, system: str | None = None) -> str:
        if not prompt.strip():
            raise ValueError("Ollama prompt'u boş olamaz.")
        payload: dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }
        if system:
            payload["system"] = system
        response = self.session.post(
            f"{self.base_url}/api/generate",
            json=payload,
            timeout=self.timeout,
        )
        response.raise_for_status()
        data = response.json()
        generated = data.get("response")
        if not isinstance(generated, str):
            raise RuntimeError("Ollama yanıtında response alanı bulunamadı.")
        return generated
