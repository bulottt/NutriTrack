from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.products import Products
from app.models.users import Users


class FoodEntries(Base):
    __tablename__ = "food_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))

    weight: Mapped[float] = mapped_column(Float)
    meal_type: Mapped[str] = mapped_column(String)
    eaten_at: Mapped[datetime] = mapped_column(DateTime)

    user: Mapped[Users] = relationship()
    product: Mapped[Products] = relationship()
