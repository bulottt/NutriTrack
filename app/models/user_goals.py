from sqlalchemy import Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.users import Users


class UserGoals(Base):
    __tablename__ = "user_goals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    calories_goal: Mapped[int] = mapped_column(Integer)
    protein_goal: Mapped[float] = mapped_column(Float)
    fat_goal: Mapped[float] = mapped_column(Float)
    carbs_goal: Mapped[float] = mapped_column(Float)

    user: Mapped[Users] = relationship()
