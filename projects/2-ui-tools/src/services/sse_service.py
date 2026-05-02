from ag_ui.core import BaseEvent


class SseService:
    @staticmethod
    def serialize(event: BaseEvent) -> str:
        return f"data: {event.model_dump_json(by_alias=True, exclude_none=True)}\n\n"
