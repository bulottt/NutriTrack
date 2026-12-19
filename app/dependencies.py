from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.sessions import Sessions
from app.models.users import Users


ROLE_LEVELS = {"user": 1, "admin": 2}


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> Users:
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Требуется вход",
        )

    session_record = db.scalar(
        select(Sessions).where(Sessions.session_id == session_id)
    )
    if session_record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Сессия не найдена",
        )

    return session_record.user


def require_user(user: Users = Depends(get_current_user)) -> Users:
    return user


def require_role(min_role: str):
    def checker(user: Users = Depends(require_user)) -> Users:
        user_level = ROLE_LEVELS.get(user.role, 0)
        required_level = ROLE_LEVELS.get(min_role, 99)

        if user_level < required_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав для выполнения действия",
            )
        return user

    return checker
