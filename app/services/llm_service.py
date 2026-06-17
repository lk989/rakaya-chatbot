import re

import httpx

from app.config import settings
from app.utils.errors import LLMConnectionError

THINK_PATTERN = re.compile(r"<think>.*?</think>\s*", re.DOTALL)


class LLMService:
    @staticmethod
    def _strip_thinking(content: str) -> str:
        return THINK_PATTERN.sub("", content).strip()

    async def chat(self, messages: list[dict], system_prompt: str | None = None) -> dict:
        all_messages = []
        if system_prompt:
            all_messages.append({"role": "system", "content": system_prompt})
        all_messages.extend(messages)

        try:
            async with httpx.AsyncClient(timeout=120) as client:
                response = await client.post(
                    f"{settings.ollama_base_url}/api/chat",
                    json={
                        "model": settings.ollama_model,
                        "messages": all_messages,
                        "stream": False,
                    },
                )
                response.raise_for_status()
                data = response.json()
                content = self._strip_thinking(data["message"]["content"])
                return {
                    "content": content,
                    "model": data.get("model", settings.ollama_model),
                }
        except httpx.ConnectError:
            raise LLMConnectionError()
