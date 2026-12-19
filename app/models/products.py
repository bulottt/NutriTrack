from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Products(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    calories: Mapped[float] = mapped_column(Float)
    proteins: Mapped[float] = mapped_column(Float)
    fats: Mapped[float] = mapped_column(Float)
    carbs: Mapped[float] = mapped_column(Float)
    package_weight: Mapped[float] = mapped_column(Float)
    package_price: Mapped[float] = mapped_column(Float)
