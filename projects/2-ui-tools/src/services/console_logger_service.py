import json
from typing import Any, Dict, Optional

from src.contracts.logger_interface import LoggerInterface


class ConsoleLoggerService(LoggerInterface):

    def log_request(self, thread_id: str, run_id: str, messages: list, tools: list) -> None:
        print(f"\n{'─' * 50}")
        print(f"  POST /run")
        print(f"  thread_id : {thread_id}")
        print(f"  run_id    : {run_id}")

        print(f"\n  messages ({len(messages)}):")
        for msg in messages:
            role = msg.get("role", "?")
            content = msg.get("content") or ""
            print(f"    [{role}] {content}")

        print(f"\n  tools ({len(tools)}):")
        for tool in tools:
            fn = tool.get("function", {})
            params = fn.get("parameters", {})
            props = list(params.get("properties", {}).keys())
            required = params.get("required", [])
            print(f"    {fn.get('name')} — {fn.get('description')}")
            print(f"      params: {props}  required: {required}")

        print(f"{'─' * 50}")

    def log_tool_call(self, tool_name: str, tool_args: Optional[Dict[str, Any]] = None) -> None:
        print(f"🔧 tool selected: {tool_name}")

    def log_progress(self, message: str) -> None:
        print(f"⏳ {message}")

    def log_error(self, message: str) -> None:
        print(f"❌ {message}")
