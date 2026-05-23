from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from fastapi import WebSocket

from app.schemas import Task, TaskCreate, TaskStatus


class TaskStorage:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id = 1

    def create_task(self, payload: TaskCreate, owner_id: int) -> Task:
        task = Task(id=self._next_id, owner_id=owner_id, **payload.model_dump())
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def list_tasks(
        self,
        owner_id: int,
        status: TaskStatus | None = None,
        min_priority: int | None = None,
    ) -> list[Task]:
        tasks = [task for task in self._tasks.values() if task.owner_id == owner_id]
        if status is not None:
            tasks = [task for task in tasks if task.status == status]
        if min_priority is not None:
            tasks = [task for task in tasks if task.priority >= min_priority]
        return sorted(tasks, key=lambda item: item.id)

    def get_task(self, task_id: int) -> Task | None:
        return self._tasks.get(task_id)

    def update_task_status(self, task_id: int, status: TaskStatus) -> Task | None:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        updated = task.model_copy(update={"status": status})
        self._tasks[task_id] = updated
        return updated

    def delete_task(self, task_id: int) -> bool:
        if task_id not in self._tasks:
            return False
        del self._tasks[task_id]
        return True

    def get_stats(self) -> dict[str, Any]:
        counts = Counter(task.status.value for task in self._tasks.values())
        return {
            "total_tasks": len(self._tasks),
            "by_status": {
                TaskStatus.todo.value: counts.get(TaskStatus.todo.value, 0),
                TaskStatus.in_progress.value: counts.get(TaskStatus.in_progress.value, 0),
                TaskStatus.done.value: counts.get(TaskStatus.done.value, 0),
            },
        }


class RoomManager:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self._rooms: dict[str, list[tuple[str, WebSocket]]] = defaultdict(list)

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._rooms[room_id].append((username, websocket))

    async def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        connections = self._rooms.get(room_id, [])
        self._rooms[room_id] = [
            (name, socket)
            for name, socket in connections
            if not (name == username and socket is websocket)
        ]
        if not self._rooms[room_id]:
            self._rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict[str, Any]) -> None:
        for _, websocket in list(self._rooms.get(room_id, [])):
            await websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return [username for username, _ in self._rooms.get(room_id, [])]


task_storage = TaskStorage()
room_manager = RoomManager()
