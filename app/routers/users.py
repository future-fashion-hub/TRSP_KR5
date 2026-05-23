from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_current_user
from app.schemas import User, UserRole

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=User)
def get_me(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    return current_user


@router.get("/{user_id}", response_model=User)
def get_user(
    user_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    role = current_user.role if user_id == current_user.id else UserRole.user
    return User(id=user_id, role=role)
