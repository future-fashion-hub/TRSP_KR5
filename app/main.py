import os

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, status

from app.routers import admin, tasks, users
from app.schemas import HealthResponse, RoomUsers
from app.storage import room_manager

app = FastAPI(title="Task and Rooms API")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/health", response_model=HealthResponse, tags=["health"])
def healthcheck() -> HealthResponse:
    return HealthResponse(status="ok", env=os.getenv("APP_ENV", "local"))


@app.get("/rooms/{room_id}/users", response_model=RoomUsers, tags=["rooms"])
def get_room_users(room_id: str) -> RoomUsers:
    return RoomUsers(room_id=room_id, users=room_manager.get_users(room_id))


@app.websocket("/ws/rooms/{room_id}")
async def room_socket(websocket: WebSocket, room_id: str) -> None:
    username = (websocket.query_params.get("username") or "").strip()
    if not username:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await room_manager.connect(room_id, username, websocket)
    await room_manager.broadcast(
        room_id,
        {
            "type": "joined",
            "room_id": room_id,
            "username": username,
        },
    )

    try:
        while True:
            payload = await websocket.receive_json()
            text = payload.get("text", "")
            if payload.get("type") != "message":
                await websocket.send_json({"type": "error", "detail": "Unsupported payload"})
                continue
            if not isinstance(text, str):
                await websocket.send_json({"type": "error", "detail": "Text must be a string"})
                continue
            if len(text) > 300:
                await websocket.send_json({"type": "error", "detail": "Message is too long"})
                continue

            await room_manager.broadcast(
                room_id,
                {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text,
                },
            )
    except WebSocketDisconnect:
        await room_manager.disconnect(room_id, username, websocket)
