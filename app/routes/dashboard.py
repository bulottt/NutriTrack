from datetime import date

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.calculations import calculate_daily_totals
from app.database import get_db
from app.db_api import get_user_entries, get_user_goal
from app.dependencies import require_user
from app.models.users import Users
from app.templates import templates

router = APIRouter()


@router.get("/dashboard")
def dashboard(
    request: Request,
    user: Users = Depends(require_user),
    db: Session = Depends(get_db),
):
    entries = get_user_entries(db, user.id)
    today_entries = [entry for entry in entries if entry.eaten_at.date() == date.today()]
    totals = calculate_daily_totals(today_entries)
    goal = get_user_goal(db, user.id)

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "current_user": user,
            "totals": totals,
            "goal": goal,
            "today": date.today(),
        },
    )
