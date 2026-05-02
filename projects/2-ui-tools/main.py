from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from ag_ui.core import RunAgentInput

from src.core.agent import Agent
from src.models.agent_input import AgentInput
from src.services.console_logger_service import ConsoleLoggerService

app = FastAPI(title="2-ui-tools", description="AG-UI compliant tool-routing agent")

logger = ConsoleLoggerService()


@app.post("/echo")
async def echo(request: Request):
    return await request.json()


@app.post("/run")
async def run(body: RunAgentInput) -> StreamingResponse:
    input = AgentInput(body)
    logger.log_request(
        thread_id=input.thread_id,
        run_id=input.run_id,
        messages=input.messages,
        tools=input.tools,
    )
    agent = Agent(logger=logger)
    return StreamingResponse(
        agent.run(input),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
