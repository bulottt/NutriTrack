from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.db_api import get_products
from app.dependencies import require_role, require_user
from app.models.food_entries import FoodEntries
from app.models.products import Products
from app.models.users import Users
from app.schemas import ProductData
from app.templates import templates

router = APIRouter()


def _validate_product(
    name: str,
    calories: float,
    proteins: float,
    fats: float,
    carbs: float,
    package_weight: float,
    package_price: float,
) -> ProductData:
    return ProductData(
        name=name,
        calories=calories,
        proteins=proteins,
        fats=fats,
        carbs=carbs,
        package_weight=package_weight,
        package_price=package_price,
    )


@router.get("/products")
def list_products(
    request: Request,
    user: Users = Depends(require_user),
    db: Session = Depends(get_db),
):
    return templates.TemplateResponse(
        request=request,
        name="products.html",
        context={
            "current_user": user,
            "products": get_products(db),
            "error": None,
        },
    )


@router.get("/products/new")
def new_product_page(
    request: Request,
    user: Users = Depends(require_role("admin")),
):
    return templates.TemplateResponse(
        request=request,
        name="product_form.html",
        context={
            "current_user": user,
            "product": None,
            "error": None,
            "form_action": "/products/new",
            "page_title": "Добавить продукт",
        },
    )


@router.post("/products/new")
def create_product(
    request: Request,
    name: str = Form(...),
    calories: float = Form(...),
    proteins: float = Form(...),
    fats: float = Form(...),
    carbs: float = Form(...),
    package_weight: float = Form(...),
    package_price: float = Form(...),
    user: Users = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    try:
        data = _validate_product(
            name, calories, proteins, fats, carbs, package_weight, package_price
        )
    except (ValidationError, ValueError) as exc:
        return templates.TemplateResponse(
            request=request,
            name="product_form.html",
            context={
                "current_user": user,
                "product": None,
                "error": str(exc),
                "form_action": "/products/new",
                "page_title": "Добавить продукт",
            },
            status_code=422,
        )

    db.add(Products(**data.model_dump()))
    db.commit()
    return RedirectResponse(url="/products", status_code=303)


@router.get("/products/{product_id:int}")
def product_detail(
    product_id: int,
    request: Request,
    user: Users = Depends(require_user),
    db: Session = Depends(get_db),
):
    product = db.get(Products, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Продукт не найден")

    return templates.TemplateResponse(
        request=request,
        name="product_detail.html",
        context={"current_user": user, "product": product},
    )


@router.get("/products/{product_id}/edit")
def edit_product_page(
    product_id: int,
    request: Request,
    user: Users = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    product = db.get(Products, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Продукт не найден")

    return templates.TemplateResponse(
        request=request,
        name="product_form.html",
        context={
            "current_user": user,
            "product": product,
            "error": None,
            "form_action": f"/products/{product_id}/edit",
            "page_title": "Изменить продукт",
        },
    )


@router.post("/products/{product_id}/edit")
def update_product(
    product_id: int,
    request: Request,
    name: str = Form(...),
    calories: float = Form(...),
    proteins: float = Form(...),
    fats: float = Form(...),
    carbs: float = Form(...),
    package_weight: float = Form(...),
    package_price: float = Form(...),
    user: Users = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    product = db.get(Products, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Продукт не найден")

    try:
        data = _validate_product(
            name, calories, proteins, fats, carbs, package_weight, package_price
        )
    except (ValidationError, ValueError) as exc:
        return templates.TemplateResponse(
            request=request,
            name="product_form.html",
            context={
                "current_user": user,
                "product": product,
                "error": str(exc),
                "form_action": f"/products/{product_id}/edit",
                "page_title": "Изменить продукт",
            },
            status_code=422,
        )

    for field, value in data.model_dump().items():
        setattr(product, field, value)
    db.commit()
    return RedirectResponse(url="/products", status_code=303)


@router.post("/products/{product_id}/delete")
def delete_product(
    product_id: int,
    request: Request,
    user: Users = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    product = db.get(Products, product_id)
    if product is not None:
        linked_entry = db.scalar(
            select(FoodEntries.id)
            .where(FoodEntries.product_id == product_id)
            .limit(1)
        )
        if linked_entry is not None:
            return templates.TemplateResponse(
                request=request,
                name="products.html",
                context={
                    "current_user": user,
                    "products": get_products(db),
                    "error": "Нельзя удалить продукт: он уже используется в дневнике питания.",
                },
                status_code=409,
            )
        db.delete(product)
        db.commit()

    return RedirectResponse(url="/products", status_code=303)
