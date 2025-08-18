from fastapi import APIRouter, Depends, Header, HTTPException, Path
from sqlalchemy.orm import Session
from ..db import get_db
from ..schemas import CategoryUpdate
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

@router.patch("/{category_id}", response_model=schemas.CategoryOut)
def update_category_route(
    category_id: int = Path(...),
    payload: CategoryUpdate = None,
    db: Session = Depends(get_db),
    x_user_id: int | None = Header(default=None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-Id required")
    # (optional) you could check ownership here by ensuring cat.user_id == x_user_id
    data = payload.model_dump(exclude_unset=True)
    try:
        return crud.update_category(db, category_id, **data)
    except ValueError:
        raise HTTPException(status_code=404, detail="Category not found")