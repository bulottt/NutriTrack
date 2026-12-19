from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class LoginData(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class RegisterData(LoginData):
    password: str = Field(min_length=8)
    confirm_password: str = Field(min_length=8)

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Пароли не совпадают")
        return self


class ProductData(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1)
    calories: float = Field(ge=0)
    proteins: float = Field(ge=0)
    fats: float = Field(ge=0)
    carbs: float = Field(ge=0)
    package_weight: float = Field(gt=0)
    package_price: float = Field(ge=0)


class DiaryEntryData(BaseModel):
    product_id: int = Field(gt=0)
    weight: float = Field(gt=0)
    meal_type: Literal["Завтрак", "Обед", "Ужин", "Перекус"]
    eaten_at: datetime


class GoalData(BaseModel):
    calories_goal: int = Field(gt=0)
    protein_goal: float = Field(ge=0)
    fat_goal: float = Field(ge=0)
    carbs_goal: float = Field(ge=0)
