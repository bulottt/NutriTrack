from datetime import datetime

import pytest
from pydantic import ValidationError

from app.schemas import DiaryEntryData, GoalData, ProductData, RegisterData


def test_product_schema_accepts_valid_product():
    data = ProductData(
        name="Творог",
        calories=121,
        proteins=17,
        fats=5,
        carbs=1.8,
        package_weight=300,
        package_price=140,
    )
    assert data.name == "Творог"


def test_product_schema_rejects_zero_package_weight():
    with pytest.raises(ValidationError):
        ProductData(
            name="Творог",
            calories=121,
            proteins=17,
            fats=5,
            carbs=1.8,
            package_weight=0,
            package_price=140,
        )


def test_diary_schema_accepts_valid_entry():
    data = DiaryEntryData(
        product_id=1,
        weight=150,
        meal_type="Завтрак",
        eaten_at=datetime(2026, 12, 19, 8, 30),
    )
    assert data.weight == 150


def test_diary_schema_rejects_invalid_meal_type():
    with pytest.raises(ValidationError):
        DiaryEntryData(
            product_id=1,
            weight=150,
            meal_type="Ночной перекус",
            eaten_at=datetime(2026, 12, 19, 8, 30),
        )


def test_goals_schema_rejects_zero_calorie_goal():
    with pytest.raises(ValidationError):
        GoalData(calories_goal=0, protein_goal=100, fat_goal=70, carbs_goal=200)


def test_register_schema_requires_matching_passwords():
    with pytest.raises(ValidationError):
        RegisterData(
            username="user",
            password="password123",
            confirm_password="different123",
        )
