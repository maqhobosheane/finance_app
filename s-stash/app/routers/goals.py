from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from ..db import get_db
from .. import crud, schemas

router = APIRouter(prefix="/goals", tags=["goals"])

@router.post("/", response_model=schemas.GoalOut)
def create_goal(
    payload: schemas.GoalCreate,
    db: Session = Depends(get_db),
    x_user_id: int | None = Header(default=None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-Id required")
    return crud.create_goal(db, x_user_id, payload.name, payload.target_amount, payload.start_date, payload.end_date)
