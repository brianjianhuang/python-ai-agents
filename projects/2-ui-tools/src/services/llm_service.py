import os
from typing import AsyncIterator, Optional

from dotenv import load_dotenv
from openai import AsyncOpenAI, APIError
from openai.types.chat import ChatCompletionChunk

from src.contracts.logger_interface import LoggerInterface

load_dotenv()

_SYSTEM_PROMPT_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "system-prompt.md")


def _load_system_prompt() -> str:
    with open(os.path.normpath(_SYSTEM_PROMPT_PATH), "r", encoding="utf-8") as f:
        return f.read()


class LlmService:
    def __init__(self, model: str, logger: Optional[LoggerInterface] = None) -> None:
        self._client = AsyncOpenAI()
        self._model = model
        self._logger = logger
        self._system_prompt = _load_system_prompt()

    async def stream(
        self, messages: list[dict], tools: list[dict]
    ) -> AsyncIterator[ChatCompletionChunk]:
        full_messages = [{"role": "system", "content": self._system_prompt}] + messages

        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=full_messages,
                tools=tools,
                tool_choice="auto",
                stream=True,
            )
        except APIError as e:
            if e.code == "insufficient_quota":
                raise ValueError(
                    "OpenAI quota exceeded. Please check your OpenAI account billing and usage limits."
                ) from e
            raise ValueError(f"OpenAI API error: {e}") from e

        async for chunk in response:
            yield chunk
