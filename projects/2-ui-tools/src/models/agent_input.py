from typing import Any
from ag_ui.core import RunAgentInput, UserMessage, AssistantMessage, ToolMessage


def _message_to_openai(msg: Any) -> dict:
    if isinstance(msg, UserMessage):
        return {"role": "user", "content": msg.content}

    if isinstance(msg, AssistantMessage):
        openai_msg: dict = {"role": "assistant", "content": msg.content}
        if msg.tool_calls:
            openai_msg["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in msg.tool_calls
            ]
        return openai_msg

    if isinstance(msg, ToolMessage):
        return {
            "role": "tool",
            "tool_call_id": msg.tool_call_id,
            "content": msg.content or "",
        }

    # Fallback for SystemMessage / DeveloperMessage / unknown
    role = getattr(msg, "role", "user")
    content = getattr(msg, "content", "")
    return {"role": str(role), "content": content or ""}


class AgentInput:
    def __init__(self, raw: RunAgentInput) -> None:
        self.thread_id: str = raw.thread_id
        self.run_id: str = raw.run_id

        self.messages: list[dict] = [_message_to_openai(m) for m in (raw.messages or [])]

        self.tools: list[dict] = [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                },
            }
            for t in (raw.tools or [])
        ]
