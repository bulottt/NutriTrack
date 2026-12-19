from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.users import Users
from app.security import hash_password, verify_password


def authenticate_user(db: Session, username: str, password: str) -> Users | None:
    user = db.scalar(select(Users).where(Users.username == username))

    if user is None or not verify_password(password, user.password):
        return None

    if not user.password.startswith("scrypt$"):
        user.password = hash_password(password)
        db.commit()

    return user
