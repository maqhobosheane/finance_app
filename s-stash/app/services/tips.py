from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import func, select, case
from .. import models
from ..crud import month_spend_by_category

SA_TIPS = {
    "transport_cap": "You have used most of your transport budget early. Consider a weekly cap and log taxi rides right after trips.",
    "data_bundle": "Data spend jumped this week. Bundles are usually cheaper than pay-as-you-go. Set a bundle reminder.",
    "eating_out": "You are over in Eating-Out. Move a small amount from Fun or set a 2-meal cook-at-home mini-goal.",
    "atm_fees": "You withdrew cash at another bank's ATM. Those fees add up. Prefer your bank's network where possible.",
    "income_save": "Income landed today. Move 5 percent into savings to protect your streak.",
}

def tips_today(db: Session, user_id: int, today: date):
    tips = []

    # Near-cap rule: 75 percent before mid-month
    cats = month_spend_by_category(db, user_id, today.year, today.month)
    mid_month = 15
    for c in cats:
        budget = Decimal(str(c["monthly_budget"]))
        spent = Decimal(str(c["spent"]))
        if budget > 0:
            ratio = (spent / budget) if budget > 0 else Decimal("0")
            if ratio >= Decimal("0.75") and today.day <= mid_month:
                tips.append({
                    "message": f"'{c['name']}' is {int(ratio*100)} percent used by mid-month.",
                    "actions": [
                        {"type": "adjust_budget", "category": c["name"], "delta": -50},
                        {"type": "shift_between_categories", "from": "Fun", "to": c["name"], "amount": 50},
                        {"type": "create_micro_goal", "amount": 100}
                    ]
                })

    # Overspend rule
    for c in cats:
        budget = Decimal(str(c["monthly_budget"]))
        spent = Decimal(str(c["spent"]))
        if budget > 0 and spent > budget:
            name = c["name"].lower()
            if "eat" in name:
                msg = SA_TIPS["eating_out"]
            else:
                msg = f"You are over budget in {c['name']}. Consider moving a small amount from another flexible category."
            tips.append({"message": msg, "actions": [{"type": "shift_between_categories", "amount": 100}]})

    # Volatility rule: current 7 days vs previous 7 days
    seven = timedelta(days=7)
    now = today
    prev = today - seven
    prev2 = prev - seven

    q = (
        select(
        models.Category.name,
        func.coalesce(
            func.sum(
                case((models.Transaction.type == "outflow", models.Transaction.amount), else_=0)
            ),
            0,
        ).label("spent"),
    )
        .join(models.Transaction, models.Transaction.category_id == models.Category.id)
        .where(models.Transaction.user_id == user_id)
        .where(models.Transaction.date >= prev)
        .where(models.Transaction.date <= now)
        .group_by(models.Category.name)
    )
    cur_map = {name: float(spent or 0) for name, spent in db.execute(q).all()}

    q2 = (
        select(
        models.Category.name,
        func.coalesce(
            func.sum(
                case((models.Transaction.type == "outflow", models.Transaction.amount), else_=0)
            ),
            0,
        ).label("spent"),
    )
        .join(models.Transaction, models.Transaction.category_id == models.Category.id)
        .where(models.Transaction.user_id == user_id)
        .where(models.Transaction.date >= prev2)
        .where(models.Transaction.date < prev)
        .group_by(models.Category.name)
    )
    prev_map = {name: float(spent or 0) for name, spent in db.execute(q2).all()}

    for name, cur_spent in cur_map.items():
        prev_spent = prev_map.get(name, 0.0)
        if prev_spent > 0 and cur_spent > 1.3 * prev_spent:
            if "data" in name.lower():
                tips.append({"message": SA_TIPS["data_bundle"], "actions": [{"type": "set_reminder", "topic": "data_bundle"}]})

    # Fee rule: recent ATM withdrawal pattern
    fee_like = (
        select(models.Transaction)
        .where(models.Transaction.user_id == user_id)
        .where(models.Transaction.type == "outflow")
        .where(models.Transaction.merchant.ilike("%ATM%"))
        .order_by(models.Transaction.date.desc())
        .limit(1)
    )
    last_atm = db.execute(fee_like).scalars().first()
    if last_atm:
        tips.append({"message": SA_TIPS["atm_fees"], "actions": [{"type": "note_bank_network"}]})

    # Income-day rule: inflow today
    inflow_today = (
        select(func.count())
        .where(models.Transaction.user_id == user_id)
        .where(models.Transaction.type == "inflow")
        .where(models.Transaction.date == today)
    )
    if (db.execute(inflow_today).scalar() or 0) > 0:
        tips.append({"message": SA_TIPS["income_save"], "actions": [{"type": "create_micro_goal", "amount": 50}]})

    return tips
