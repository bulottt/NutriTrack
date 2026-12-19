from fastapi import APIRouter
from fastapi.responses import RedirectResponse

router = APIRouter()


@router.get("/")
def home():
    """Send the visitor to the application dashboard.

    Anonymous visitors are redirected to /login by the 401 handler in main.py.
    Authenticated visitors are sent to /dashboard.
    """
    return RedirectResponse(url="/dashboard", status_code=303)
