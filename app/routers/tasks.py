from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.dependencies import get_current_user, get_storage
from app.schemas import Task, TaskCreate, TaskStatus, TaskStatusUpdate, User
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _get_owned_task(storage: TaskStorage, task_id: int, user_id: int) -> Task:
    task = storage.get_task(task_id)
    if task is None or task.owner_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Task:
    return storage.create_task(payload, owner_id=current_user.id)


@router.get("", response_model=list[Task])
def list_tasks(
    current_user: Annotated[User, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
    status_filter: Annotated[TaskStatus | None, Query(alias="status")] = None,
    min_priority: Annotated[int | None, Query(ge=1, le=5)] = None,
) -> list[Task]:
    return storage.list_tasks(
        owner_id=current_user.id,
        status=status_filter,
        min_priority=min_priority,
    )


@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Task:
    return _get_owned_task(storage, task_id, current_user.id)


@router.patch("/{task_id}/status", response_model=Task)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> Task:
    _get_owned_task(storage, task_id, current_user.id)
    updated = storage.update_task_status(task_id, payload.status)
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return updated


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> None:
    _get_owned_task(storage, task_id, current_user.id)
    storage.delete_task(task_id)
