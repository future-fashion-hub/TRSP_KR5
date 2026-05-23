from enum import Enum

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class UserRole(str, Enum):
    user = "user"
    admin = "admin"


class User(BaseModel):
    id: int
    role: UserRole = UserRole.user


class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=80)
    description: str | None = None
    status: TaskStatus
    priority: int = Field(ge=1, le=5)


class Task(TaskCreate):
    id: int
    owner_id: int


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class RoomUsers(BaseModel):
    room_id: str
    users: list[str]


class HealthResponse(BaseModel):
    status: str
    env: str
