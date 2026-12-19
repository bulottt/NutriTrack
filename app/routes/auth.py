import secrets

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import authenticate_user
from app.database import get_db
from app.models.sessions import Sessions
from app.models.users import Users
from app.schemas import LoginData, RegisterData
from app.security import hash_password
from app.templates import templates


router = APIRouter()
COOKIE_MAX_AGE = 60 * 60 * 24 * 30


@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"error": None},
    )


@router.post("/register")
def register(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
):
    try:
        data = RegisterData(
            username=username.strip(),
            password=password,
            confirm_password=confirm_password,
        )
    except ValidationError as exc:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "; ".join(error["msg"] for error in exc.errors())},
            status_code=422,
        )

    existing_user = db.scalar(select(Users).where(Users.username == data.username))
    if existing_user:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Такое имя пользователя уже занято"},
            status_code=409,
        )

    user = Users(
        username=data.username,
        password=hash_password(data.password),
        role="user",
    )
    db.add(user)
    db.commit()

    return RedirectResponse(url="/login?registered=1", status_code=303)


@router.get("/login")
def login_page(request: Request, registered: bool = False):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": None, "registered": registered},
    )


@router.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    try:
        data = LoginData(username=username.strip(), password=password)
    except ValidationError as exc:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                "error": "; ".join(error["msg"] for error in exc.errors()),
                "registered": False,
            },
            status_code=422,
        )

    user = authenticate_user(db, data.username, data.password)
    if user is None:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                "error": "Неверное имя пользователя или пароль",
                "registered": False,
            },
            status_code=401,
        )

    session_id = secrets.token_hex(16)
    db.add(Sessions(session_id=session_id, user_id=user.id))
    db.commit()

    response = RedirectResponse(url="/dashboard", status_code=303)
    response.set_cookie(
        key="session_id",
        value=session_id,
        max_age=COOKIE_MAX_AGE,
        httponly=True,
        samesite="lax",
        secure=False,  # Для локальной разработки; на HTTPS-сервере включить True.
        path="/",
    )
    return response


@router.post("/logout")
def logout(
    request: Request,
    db: Session = Depends(get_db),
):
    session_id = request.cookies.get("session_id")
    if session_id:
        session_record = db.scalar(
            select(Sessions).where(Sessions.session_id == session_id)
        )
        if session_record is not None:
            db.delete(session_record)
            db.commit()

    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("session_id", path="/")
    return response
