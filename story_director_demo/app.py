from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from pydantic import ValidationError

from runtime.schemas import UserMessage
from runtime.story_runtime import StoryRuntime


BASE_DIR = Path(__file__).resolve().parent
STORY_PATH = BASE_DIR / "stories" / "midnight_apartment.yaml"
WEB_INDEX = BASE_DIR / "web" / "index.html"

app = FastAPI(title="Realtime Story Director Demo")
runtime = StoryRuntime(STORY_PATH)


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(WEB_INDEX)


@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str) -> None:
    await websocket.accept()
    try:
        while True:
            payload = await websocket.receive_json()
            try:
                message = UserMessage.model_validate(payload)
            except ValidationError as exc:
                await websocket.send_json(
                    {
                        "type": "error",
                        "message": "Invalid user_message payload.",
                        "details": exc.errors(),
                    }
                )
                continue

            response = runtime.handle_user_message(session_id, message.text)
            await websocket.send_json(response.model_dump())
    except WebSocketDisconnect:
        return
