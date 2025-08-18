from sqlalchemy.orm import Session
from sqlalchemy import func, select
from datetime import date
from decimal import Decimal
from . import models, utils

# Users
def create_user(db: Session, name: str, email: str, password: str) -> models.User:
    user = models.User(name=name, email=email, password_hash=utils.hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    # create a default cash account
    acc = models.Account(user_id=user.id, type="cash", display_name="Cash")
    db.add(acc)
    db.commit()
    return user

# Categories
def create_category(db: Session, user_id: int, name: str, monthly_budget: Decimal, is_fixed: bool) -> models.Category:
    cat = models.Category(user_id=user_id, name=name, monthly_budget=monthly_budget, is_fixed=is_fixed)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat

def list_categories(db: Session, user_id: int):
    return db.execute(select(models.Category).where(models.Category.user_id == user_id)).scalars().all()

# Transactions
def create_transaction(db: Session, user_id: int, **payload) -> models.Transaction:
    tx = models.Transaction(user_id=user_id, **payload)
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx

def list_transactions(db: Session, user_id: int, start: date | None = None, end: date | None = None):
    stmt = select(models.Transaction).where(models.Transaction.user_id == user_id)
    if start:
        stmt = stmt.where(models.Transaction.date >= start)
    if end:
        stmt = stmt.where(models.Transaction.date <= end)
    stmt = stmt.order_by(models.Transaction.date.desc())
    return db.execute(stmt).scalars().all()

# Goals
def create_goal(db: Session, user_id: int, name: str, target_amount: Decimal, start_date: date, end_date=None) -> models.Goal:
    goal = models.Goal(
        user_id=user_id,
        name=name,
        target_amount=target_amount,
        saved_amount=Decimal("0"),
        start_date=start_date,
        end_date=end_date,
        status="active",
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal

def add_to_goal(db: Session, goal_id: int, amount: Decimal) -> models.Goal:
    goal = db.get(models.Goal, goal_id)
    if not goal:
        raise ValueError("Goal not found")
    goal.saved_amount = (goal.saved_amount or Decimal("0")) + Decimal(amount)
    if goal.saved_amount >= goal.target_amount:
        goal.status = "done"
    db.commit()
    db.refresh(goal)
    return goal

# Aggregations for tips and insights
def month_spend_by_category(db: Session, user_id: int, year: int, month: int):
    from sqlalchemy import extract
    amt = func.coalesce(func.sum(models.Transaction.amount), 0)
    stmt = (
        select(models.Category.id, models.Category.name, models.Category.monthly_budget, amt.label("spent"))
        .join(models.Transaction, models.Transaction.category_id == models.Category.id, isouter=True)
        .where(models.Category.user_id == user_id)
        .where(func.extract("year", models.Transaction.date) == year)
        .where(func.extract("month", models.Transaction.date) == month)
        .where((models.Transaction.type == "outflow") | (models.Transaction.type.is_(None)))
        .group_by(models.Category.id)
    )
    rows = db.execute(stmt).all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "monthly_budget": float(r.monthly_budget or 0),
            "spent": float(r.spent or 0),
        }
        for r in rows
    ]

def weekly_outflows(db: Session, user_id: int, week_start: date, week_end: date):
    amt = func.coalesce(func.sum(models.Transaction.amount), 0)
    stmt = (
        select(amt)
        .where(models.Transaction.user_id == user_id)
        .where(models.Transaction.type == "outflow")
        .where(models.Transaction.date >= week_start)
        .where(models.Transaction.date <= week_end)
    )
    total = db.execute(stmt).scalar() or 0
    return float(total)

def top_categories_in_range(db: Session, user_id: int, start: date, end: date, limit: int = 3):
    from sqlalchemy import desc
    amt = func.coalesce(func.sum(models.Transaction.amount), 0)
    stmt = (
        select(models.Category.name, amt.label("spent"))
        .join(models.Transaction, models.Transaction.category_id == models.Category.id)
        .where(models.Transaction.user_id == user_id)
        .where(models.Transaction.type == "outflow")
        .where(models.Transaction.date >= start)
        .where(models.Transaction.date <= end)
        .group_by(models.Category.name)
        .order_by(desc("spent"))
        .limit(limit)
    )
    return [{"category": name, "spent": float(spent or 0)} for name, spent in db.execute(stmt).all()]

def update_category(db: Session, category_id: int, **fields) -> models.Category:
    cat = db.get(models.Category, category_id)
    if not cat:
        raise ValueError("Category not found")
    for k, v in fields.items():
        if v is not None and hasattr(cat, k):
            setattr(cat, k, v)
    db.commit()
    db.refresh(cat)
    return cat

def create_default_categories(db, user_id: int):
    defaults = [
        ("Rent", 3000),
        ("Groceries", 1200),
        ("Transport", 600),
        ("Data", 300),
        ("Eating-Out", 400),
        ("Fun", 300),
    ]
    for name, budget in defaults:
        obj = models.Category(user_id=user_id, name=name, monthly_budget=float(budget))
        db.add(obj)
    db.commit()
