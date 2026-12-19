from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.calculations import calculate_cost, calculate_nutrients
from app.database import get_db
from app.dependencies import require_user
from app.models.food_entries import FoodEntries
from app.models.products import Products
from app.models.users import Users
from app.schemas import DiaryEntryData

router = APIRouter()


@router.post("/api/diary")
def create_diary_entry_api(
    data: DiaryEntryData,
    user: Users = Depends(require_user),
    db: Session = Depends(get_db),
):
    product = db.get(Products, data.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Продукт не найден")

    entry = FoodEntries(
        user_id=user.id,
        product_id=product.id,
        weight=data.weight,
        meal_type=data.meal_type,
        eaten_at=data.eaten_at,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)

    calories, proteins, fats, carbs = calculate_nutrients(
        product.calories,
        product.proteins,
        product.fats,
        product.carbs,
        entry.weight,
    )
    cost = calculate_cost(product.package_price, product.package_weight, entry.weight)

    return {
        "message": "Запись добавлена",
        "entry": {
            "id": entry.id,
            "product_name": product.name,
            "weight": round(entry.weight, 2),
            "meal_type": entry.meal_type,
            "eaten_at": entry.eaten_at.strftime("%d.%m.%Y %H:%M"),
            "calories": round(calories, 2),
            "proteins": round(proteins, 2),
            "fats": round(fats, 2),
            "carbs": round(carbs, 2),
            "cost": round(cost, 2),
        },
    }
