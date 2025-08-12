from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from ..db import get_db
from ..services.tips import tips_today
from ..schemas import TipOut

router = APIRouter(prefix="/tips", tags=["tips"])

@router.get("/today", response_model=list[TipOut])
def get_tips(
    db: Session = Depends(get_db),
    x_user_id: int | None = Header(default=None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-Id required")
    return tips_today(db, x_user_id, date.today())
