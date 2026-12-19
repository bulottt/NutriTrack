from datetime import date, datetime

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.calculations import calculate_cost, calculate_nutrients, calculate_daily_totals
from app.database import get_db
from app.db_api import get_products, get_user_entries
from app.dependencies import require_user
from app.models.food_entries import FoodEntries
from app.models.products import Products
from app.models.users import Users
from app.schemas import DiaryEntryData
from app.templates import templates

router = APIRouter()


def entry_to_dict(entry: FoodEntries) -> dict:
    calories, proteins, fats, carbs = calculate_nutrients(
        entry.product.calories,
        entry.product.proteins,
        entry.product.fats,
        entry.product.carbs,
        entry.weight,
    )
    cost = calculate_cost(
        entry.product.package_price,
        entry.product.package_weight,
        entry.weight,
    )
    return {
        "id": entry.id,
        "product_name": entry.product.name,
        "weight": round(entry.weight, 2),
        "meal_type": entry.meal_type,
        "eaten_at": entry.eaten_at.strftime("%d.%m.%Y %H:%M"),
        "calories": round(calories, 2),
        "proteins": round(proteins, 2),
        "fats": round(fats, 2),
        "carbs": round(carbs, 2),
        "cost": round(cost, 2),
    }


@router.get("/diary")
def diary_page(
    request: Request,
    user: Users = Depends(require_user),
    db: Session = Depends(get_db),
):
    entries = get_user_entries(db, user.id)
    today_entries = [entry for entry in entries if entry.eaten_at.date() == date.today()]
    return templates.TemplateResponse(
        request=request,
        name="diary.html",
        context={
            "current_user": user,
            "entries": [entry_to_dict(entry) for entry in entries],
            "products": get_products(db),
            "totals": calculate_daily_totals(today_entries),
            "now_value": datetime.now().strftime("%Y-%m-%dT%H:%M"),
            "error": None,
        },
    )


@router.post("/diary")
def add_diary_entry_form(
    request: Request,
    product_id: int = Form(...),
    weight: float = Form(...),
    meal_type: str = Form(...),
    eaten_at: datetime = Form(...),
    user: Users = Depends(require_user),
    db: Session = Depends(get_db),
):
    try:
        data = DiaryEntryData(
            product_id=product_id,
            weight=weight,
            meal_type=meal_type,
            eaten_at=eaten_at,
        )
    except ValidationError as exc:
        entries = get_user_entries(db, user.id)
        today_entries = [entry for entry in entries if entry.eaten_at.date() == date.today()]
        return templates.TemplateResponse(
            request=request,
            name="diary.html",
            context={
                "current_user": user,
                "entries": [entry_to_dict(entry) for entry in entries],
                "products": get_products(db),
                "totals": calculate_daily_totals(today_entries),
                "now_value": datetime.now().strftime("%Y-%m-%dT%H:%M"),
                "error": "; ".join(error["msg"] for error in exc.errors()),
            },
            status_code=422,
        )

    product = db.get(Products, data.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Продукт не найден")

    db.add(
        FoodEntries(
            user_id=user.id,
            product_id=product.id,
            weight=data.weight,
            meal_type=data.meal_type,
            eaten_at=data.eaten_at,
        )
    )
    db.commit()
    return RedirectResponse(url="/diary", status_code=303)


@router.post("/diary/{entry_id}/delete")
def delete_diary_entry(
    entry_id: int,
    user: Users = Depends(require_user),
    db: Session = Depends(get_db),
):
    entry = db.get(FoodEntries, entry_id)
    if entry is not None and entry.user_id == user.id:
        db.delete(entry)
        db.commit()
    return RedirectResponse(url="/diary", status_code=303)
