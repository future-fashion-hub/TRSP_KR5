from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_storage, require_admin
from app.schemas import User
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=dict[str, Any])
def get_stats(
    _: Annotated[User, Depends(require_admin)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> dict[str, Any]:
    return storage.get_stats()


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_any_task(
    task_id: int,
    _: Annotated[User, Depends(require_admin)],
    storage: Annotated[TaskStorage, Depends(get_storage)],
) -> None:
    if not storage.delete_task(task_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
