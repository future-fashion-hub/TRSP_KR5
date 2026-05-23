from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from app.schemas import User, UserRole
from app.storage import TaskStorage, task_storage


def get_current_user(
    x_user_id: Annotated[str | None, Header()] = None,
    x_user_role: Annotated[str | None, Header()] = None,
) -> User:
    if x_user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id header is required",
        )
    try:
        user_id = int(x_user_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id must be an integer",
        ) from exc

    role_value = x_user_role or UserRole.user.value
    try:
        role = UserRole(role_value)
    except ValueError:
        role = UserRole.user

    return User(id=user_id, role=role)


def require_admin(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    if current_user.role != UserRole.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges are required",
        )
    return current_user


def get_storage() -> TaskStorage:
    return task_storage
