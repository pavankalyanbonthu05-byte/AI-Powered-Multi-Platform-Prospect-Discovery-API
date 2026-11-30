import json
import logging
from typing import Any, Dict, Optional
import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)


class LLMService:
    """Async client for Groq LLM API with structured JSON output."""

    def __init__(self) -> None:
        self.settings = get_settings()

    async def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        fast: bool = False,
        temperature: float = 0.1,
    ) -> Optional[Dict[str, Any]]:
        if not self.settings.groq_api_key:
            logger.warning("GROQ_API_KEY is not configured; skipping LLM call.")
            return None

        model = self.settings.groq_fast_model if fast else self.settings.groq_model
        headers = {
            "Authorization": f"Bearer {self.settings.groq_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "response_format": {"type": "json_object"},
        }

        try:
            async with httpx.AsyncClient(timeout=self.settings.request_timeout) as client:
                resp = await client.post(self.settings.groq_base_url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
                content = data["choices"][0]["message"]["content"]
                return json.loads(content)
        except Exception as exc:
            logger.warning("LLM request failed (%s): %s", model, exc)
            return None
