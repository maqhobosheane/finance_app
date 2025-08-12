from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from ..db import get_db
from .. import crud, schemas

router = APIRouter(prefix="/categories", tags=["categories"])

@router.post("/", response_model=schemas.CategoryOut)
def create_category(
    payload: schemas.CategoryCreate,
    db: Session = Depends(get_db),
    x_user_id: int | None = Header(default=None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-Id required")
    return crud.create_category(db, x_user_id, payload.name, payload.monthly_budget, payload.is_fixed)

@router.get("/", response_model=list[schemas.CategoryOut])
def list_categories(
    db: Session = Depends(get_db),
    x_user_id: int | None = Header(default=None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-Id required")
    return crud.list_categories(db, x_user_id)
