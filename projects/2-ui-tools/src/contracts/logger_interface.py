from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class LoggerInterface(ABC):

    @abstractmethod
    def log_request(self, thread_id: str, run_id: str, messages: list, tools: list) -> None:
        pass

    @abstractmethod
    def log_tool_call(self, tool_name: str, tool_args: Optional[Dict[str, Any]] = None) -> None:
        pass

    @abstractmethod
    def log_progress(self, message: str) -> None:
        pass

    @abstractmethod
    def log_error(self, message: str) -> None:
        pass
