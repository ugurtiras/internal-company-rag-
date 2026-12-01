"""Ollama client over its OpenAI-compatible-ish /api/chat endpoint."""

import httpx

from src.llm.base import LLMError


class OllamaLLM:
    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434",
        temperature: float = 0.1,
        timeout_s: float = 120.0,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.temperature = temperature
        self.timeout_s = timeout_s

    def generate(self, system: str, user: str) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "options": {"temperature": self.temperature},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        try:
            with httpx.Client(timeout=self.timeout_s) as client:
                response = client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise LLMError(
                f"Ollama request failed ({self.base_url}). Is 'ollama serve' running "
                f"and the model '{self.model}' pulled? Error: {exc}"
            ) from exc

        content = (response.json().get("message") or {}).get("content", "")
        if not content.strip():
            raise LLMError("Ollama returned an empty answer")
        return content.strip()
