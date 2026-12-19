from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.food_entries import FoodEntries
from app.models.products import Products
from app.models.user_goals import UserGoals


def get_products(db: Session):
    return db.scalars(select(Products).order_by(Products.name)).all()


def get_user_entries(db: Session, user_id: int):
    return db.scalars(
        select(FoodEntries)
        .options(joinedload(FoodEntries.product))
        .where(FoodEntries.user_id == user_id)
        .order_by(FoodEntries.eaten_at.desc())
    ).all()


def get_user_goal(db: Session, user_id: int):
    return db.scalar(select(UserGoals).where(UserGoals.user_id == user_id))
