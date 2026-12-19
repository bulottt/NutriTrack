from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import get_db
from app.db_api import get_user_goal
from app.dependencies import require_user
from app.models.user_goals import UserGoals
from app.models.users import Users
from app.schemas import GoalData
from app.templates import templates

router = APIRouter()


@router.get("/goals")
def goals_page(
    request: Request,
    user: Users = Depends(require_user),
    db: Session = Depends(get_db),
):
    return templates.TemplateResponse(
        request=request,
        name="goals.html",
        context={
            "current_user": user,
            "goal": get_user_goal(db, user.id),
            "error": None,
        },
    )


@router.post("/goals")
def save_goals(
    request: Request,
    calories_goal: int = Form(...),
    protein_goal: float = Form(...),
    fat_goal: float = Form(...),
    carbs_goal: float = Form(...),
    user: Users = Depends(require_user),
    db: Session = Depends(get_db),
):
    try:
        data = GoalData(
            calories_goal=calories_goal,
            protein_goal=protein_goal,
            fat_goal=fat_goal,
            carbs_goal=carbs_goal,
        )
    except ValidationError as exc:
        return templates.TemplateResponse(
            request=request,
            name="goals.html",
            context={
                "current_user": user,
                "goal": get_user_goal(db, user.id),
                "error": "; ".join(error["msg"] for error in exc.errors()),
            },
            status_code=422,
        )

    goal = get_user_goal(db, user.id)
    if goal is None:
        db.add(UserGoals(user_id=user.id, **data.model_dump()))
    else:
        for field, value in data.model_dump().items():
            setattr(goal, field, value)

    db.commit()
    return RedirectResponse(url="/goals", status_code=303)
