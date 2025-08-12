from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from ..db import get_db
from .. import crud, schemas
from datetime import date

router = APIRouter(prefix="/transactions", tags=["transactions"])

@router.post("/", response_model=schemas.TransactionOut)
def create_tx(
    payload: schemas.TransactionCreate,
    db: Session = Depends(get_db),
    x_user_id: int | None = Header(default=None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-Id required")
    return crud.create_transaction(db, x_user_id, **payload.model_dump())

@router.get("/", response_model=list[schemas.TransactionOut])
def list_txs(
    start: date | None = None,
    end: date | None = None,
    db: Session = Depends(get_db),
    x_user_id: int | None = Header(default=None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-Id required")
    return crud.list_transactions(db, x_user_id, start, end)
