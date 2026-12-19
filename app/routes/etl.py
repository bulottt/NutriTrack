from io import BytesIO
from uuid import uuid4

import pandas as pd
from fastapi import APIRouter, Depends, File, Request, UploadFile
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import BASE_DIR, get_db
from app.dependencies import require_role
from app.models.products import Products
from app.models.users import Users
from app.schemas import ProductData
from app.templates import templates

router = APIRouter()
UPLOAD_DIR = BASE_DIR / "app" / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_FILE_SIZE = 2 * 1024 * 1024


@router.get("/products/import")
def import_page(
    request: Request,
    user: Users = Depends(require_role("admin")),
):
    return templates.TemplateResponse(
        request=request,
        name="import.html",
        context={"current_user": user, "message": None, "error": None},
    )


@router.post("/products/import")
async def import_products(
    request: Request,
    file: UploadFile = File(...),
    user: Users = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        return templates.TemplateResponse(
            request=request,
            name="import.html",
            context={
                "current_user": user,
                "message": None,
                "error": "Нужно загрузить CSV-файл.",
            },
            status_code=400,
        )

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        return templates.TemplateResponse(
            request=request,
            name="import.html",
            context={
                "current_user": user,
                "message": None,
                "error": "Размер файла не должен превышать 2 МБ.",
            },
            status_code=413,
        )

    try:
        frame = pd.read_csv(BytesIO(content))
        required_columns = {
            "name", "calories", "proteins", "fats", "carbs",
            "package_weight", "package_price",
        }
        if not required_columns.issubset(frame.columns):
            raise ValueError("В CSV не хватает обязательных колонок.")

        added = 0
        for row in frame.to_dict(orient="records"):
            data = ProductData.model_validate(row)
            db.add(Products(**data.model_dump()))
            added += 1

        if added == 0:
            raise ValueError("В CSV нет строк с продуктами.")

        db.commit()
        saved_path = UPLOAD_DIR / f"{uuid4().hex}.csv"
        saved_path.write_bytes(content)
    except (UnicodeDecodeError, pd.errors.ParserError, ValidationError, ValueError) as exc:
        db.rollback()
        return templates.TemplateResponse(
            request=request,
            name="import.html",
            context={
                "current_user": user,
                "message": None,
                "error": f"Не удалось обработать файл: {exc}",
            },
            status_code=422,
        )

    return templates.TemplateResponse(
        request=request,
        name="import.html",
        context={
            "current_user": user,
            "message": f"Добавлено продуктов: {added}",
            "error": None,
        },
    )
