from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from datetime import date, timedelta
from sqlalchemy import func, select
from ..db import get_db
from .. import crud, schemas
from ..models import Transaction

router = APIRouter(prefix="/insights", tags=["insights"])

@router.get("/week", response_model=schemas.InsightOut)
def weekly(
    db: Session = Depends(get_db),
    x_user_id: int | None = Header(default=None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-Id required")

    today = date.today()
    week_end = today
    week_start = today - timedelta(days=6)

    total_outflow = crud.weekly_outflows(db, x_user_id, week_start, week_end)
    top_categories = crud.top_categories_in_range(db, x_user_id, week_start, week_end)

    avg_spend = round(total_outflow / 7.0, 2)

    day_amt = func.coalesce(func.sum(Transaction.amount), 0)
    stmt = (
        select(Transaction.date, day_amt.label("spent"))
        .where(Transaction.user_id == x_user_id)
        .where(Transaction.type == "outflow")
        .where(Transaction.date >= week_start)
        .where(Transaction.date <= week_end)
        .group_by(Transaction.date)
    )
    rows = list(db.execute(stmt).all())
    overspend_days = sum(1 for _, spent in rows if float(spent or 0) > avg_spend)

    volatility_flags = []
    prev_week_start = week_start - timedelta(days=7)
    prev_week_end = week_start - timedelta(days=1)
    cur_top = {x["category"]: x["spent"] for x in top_categories}
    prev_top = {x["category"]: x["spent"] for x in crud.top_categories_in_range(db, x_user_id, prev_week_start, prev_week_end)}
    for cat, cur_val in cur_top.items():
        prev_val = prev_top.get(cat, 0)
        if prev_val > 0 and cur_val > 1.3 * prev_val:
            volatility_flags.append(f"{cat} rose sharply week over week")

    return schemas.InsightOut(
        week_start=week_start,
        week_end=week_end,
        total_outflow=round(total_outflow, 2),
        top_categories=top_categories,
        avg_spend_per_day=avg_spend,
        overspend_days=overspend_days,
        volatility_flags=volatility_flags,
    )
