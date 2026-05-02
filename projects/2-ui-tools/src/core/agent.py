import os
from typing import AsyncIterator, Optional

from ag_ui.core import (
    RunErrorEvent,
    RunFinishedEvent,
    RunStartedEvent,
    TextMessageContentEvent,
    TextMessageEndEvent,
    TextMessageStartEvent,
    ToolCallArgsEvent,
    ToolCallEndEvent,
    ToolCallStartEvent,
)

from src.contracts.logger_interface import LoggerInterface
from src.models.agent_input import AgentInput
from src.services.llm_service import LlmService
from src.services.sse_service import SseService


class Agent:
    def __init__(self, logger: Optional[LoggerInterface] = None) -> None:
        model = os.getenv("OPEN_AI_MODEL_NAME")
        if not model:
            raise ValueError("OPEN_AI_MODEL_NAME environment variable is not set")

        self._llm = LlmService(model=model, logger=logger)
        self._logger = logger

    async def run(self, input: AgentInput) -> AsyncIterator[str]:
        yield SseService.serialize(
            RunStartedEvent(thread_id=input.thread_id, run_id=input.run_id)
        )

        # index -> {"id": tool_call_id, "name": tool_name}
        tracked: dict[int, dict] = {}
        text_message_id: Optional[str] = None

        try:
            async for chunk in self._llm.stream(input.messages, input.tools):
                choice = chunk.choices[0] if chunk.choices else None
                if not choice:
                    continue

                delta = choice.delta
                finish = choice.finish_reason

                if delta.content:
                    if text_message_id is None:
                        import uuid
                        text_message_id = str(uuid.uuid4())
                        yield SseService.serialize(
                            TextMessageStartEvent(message_id=text_message_id)
                        )
                    yield SseService.serialize(
                        TextMessageContentEvent(
                            message_id=text_message_id,
                            delta=delta.content,
                        )
                    )

                for tc in delta.tool_calls or []:
                    if tc.index not in tracked:
                        tracked[tc.index] = {"id": tc.id, "name": tc.function.name}
                        if self._logger:
                            self._logger.log_tool_call(tc.function.name or "")
                        yield SseService.serialize(
                            ToolCallStartEvent(
                                tool_call_id=tc.id,
                                tool_call_name=tc.function.name,
                            )
                        )

                    if tc.function and tc.function.arguments:
                        yield SseService.serialize(
                            ToolCallArgsEvent(
                                tool_call_id=tracked[tc.index]["id"],
                                delta=tc.function.arguments,
                            )
                        )

                if finish == "tool_calls":
                    for entry in tracked.values():
                        yield SseService.serialize(
                            ToolCallEndEvent(tool_call_id=entry["id"])
                        )

                if finish == "stop" and text_message_id is not None:
                    yield SseService.serialize(
                        TextMessageEndEvent(message_id=text_message_id)
                    )

        except Exception as e:
            if self._logger:
                self._logger.log_error(str(e))
            yield SseService.serialize(RunErrorEvent(message=str(e)))
            return

        yield SseService.serialize(
            RunFinishedEvent(thread_id=input.thread_id, run_id=input.run_id)
        )
