import os
from dataclasses import dataclass

from google import genai


@dataclass(frozen=True)
class LLMMessage:
    role: str
    text: str


class GeminiLLM:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("Missing GEMINI_API_KEY environment variable.")

        self._client = genai.Client(api_key=api_key)
        self._model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    def generate(self, messages: list[LLMMessage]) -> str:
        prompt = "\n".join(f"{message.role}: {message.text}" for message in messages)
        response = self._client.models.generate_content(
            model=self._model,
            contents=prompt,
        )
        return response.text or ""
