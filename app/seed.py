from sqlalchemy import select, func

from app.database import Base, SessionLocal, engine
from app.models import Products, Users
from app.security import hash_password, verify_password
import app.models


USERS = [
    ("admin", "admin12345", "admin"),
    ("test_user", "qwerty12345", "user"),
]

# Только тестовые значения для первоначальной проверки приложения.
PRODUCTS = [
    ("Творог 5%", 121, 17, 5, 1.8, 300, 140),
    ("Овсянка", 366, 12.3, 6.1, 59.5, 500, 90),
    ("Банан", 89, 1.1, 0.3, 22.8, 1000, 130),
]

# Пароли из самой первой версии seed.py, где использовался SHA-256.
# Если такая старая тестовая запись найдётся, обновим её до текущего пароля.
LEGACY_DEFAULT_PASSWORDS = {
    "admin": ("12345", "admin12345"),
    "test_user": ("qwerty", "qwerty12345"),
}


def init_db():
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        for username, password, role in USERS:
            existing_user = db.scalar(
                select(Users).where(Users.username == username)
            )

            if existing_user is None:
                db.add(
                    Users(
                        username=username,
                        password=hash_password(password),
                        role=role,
                    )
                )
            elif not existing_user.password.startswith("scrypt$"):
                # Обновляем только известные тестовые пароли из старого seed.py.
                legacy_passwords = LEGACY_DEFAULT_PASSWORDS.get(username, ())
                if any(
                    verify_password(old_password, existing_user.password)
                    for old_password in legacy_passwords
                ):
                    existing_user.password = hash_password(password)
                    existing_user.role = role

        if db.scalar(select(func.count()).select_from(Products)) == 0:
            for name, calories, proteins, fats, carbs, package_weight, package_price in PRODUCTS:
                db.add(
                    Products(
                        name=name,
                        calories=calories,
                        proteins=proteins,
                        fats=fats,
                        carbs=carbs,
                        package_weight=package_weight,
                        package_price=package_price,
                    )
                )

        db.commit()


if __name__ == "__main__":
    init_db()
