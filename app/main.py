from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.database import BASE_DIR
from app.routes.api import router as api_router
from app.routes.auth import router as auth_router
from app.routes.dashboard import router as dashboard_router
from app.routes.diary import router as diary_router
from app.routes.etl import router as etl_router
from app.routes.goals import router as goals_router
from app.routes.home import router as home_router
from app.routes.products import router as products_router
from app.seed import init_db
from app.templates import templates


app = FastAPI(title="NutriTrack")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Как и в учебном student_stats, таблицы и тестовые данные проверяются при старте.
init_db()

app.include_router(home_router)
app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(products_router)
app.include_router(diary_router)
app.include_router(goals_router)
app.include_router(api_router)
app.include_router(etl_router)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if exc.status_code == 401:
        if request.url.path.startswith("/api/"):
            return JSONResponse({"detail": exc.detail}, status_code=401)
        response = RedirectResponse(url="/login", status_code=303)
        response.delete_cookie("session_id", path="/")
        return response

    if exc.status_code == 403:
        return templates.TemplateResponse(
            request=request,
            name="403.html",
            context={"detail": exc.detail},
            status_code=403,
        )

    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)


@app.exception_handler(StarletteHTTPException)
async def starlette_http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return JSONResponse({"detail": "Страница не найдена"}, status_code=404)
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)
