"""
Seed demo user, categories, and some transactions.

Run server first:
  uvicorn app.main:app --reload
Then in another terminal:
  python scripts/seed.py
"""
from datetime import date, timedelta
from decimal import Decimal
from random import randint
from sqlalchemy.orm import Session
from app.db import SessionLocal
from app import crud, models

DB: Session = SessionLocal()

# create demo user if not exists
email = "demo@student.za"
user = DB.query(models.User).filter(models.User.email == email).first()
if not user:
    user = crud.create_user(DB, name="Demo Student", email=email, password="password123")

user_id = user.id

# categories
defaults = [
    ("Rent", 3000, True),
    ("Groceries", 1200, False),
    ("Transport", 600, False),
    ("Data", 300, False),
    ("Eating-Out", 400, False),
    ("Fun", 300, False),
]
existing = {c.name for c in crud.list_categories(DB, user_id)}
for name, budget, fixed in defaults:
    if name not in existing:
        crud.create_category(DB, user_id, name, Decimal(budget), fixed)

# a few days of transactions
cats = {c.name: c.id for c in crud.list_categories(DB, user_id)}
start = date.today() - timedelta(days=10)
for i in range(10):
    d = start + timedelta(days=i)
    # inflow on day 3
    if i == 3:
        crud.create_transaction(
            DB, user_id,
            account_id=None, category_id=None,
            amount=Decimal("1500.00"), type="inflow",
            method="eft", merchant="Bursary", note="stipend", date=d
        )
    # outflows
    crud.create_transaction(
        DB, user_id,
        account_id=None, category_id=cats["Groceries"],
        amount=Decimal(randint(50, 150)), type="outflow",
        method="card", merchant="Shoprite", note=None, date=d
    )
    if i % 3 == 0:
        crud.create_transaction(
            DB, user_id,
            account_id=None, category_id=cats["Transport"],
            amount=Decimal(randint(20, 50)), type="outflow",
            method="cash", merchant="Minibus Taxi", note=None, date=d
        )
    if i % 4 == 0:
        crud.create_transaction(
            DB, user_id,
            account_id=None, category_id=cats["Data"],
            amount=Decimal(randint(30, 80)), type="outflow",
            method="card", merchant="Mobile Bundle", note=None, date=d
        )
    if i in (2, 7):
        crud.create_transaction(
            DB, user_id,
            account_id=None, category_id=cats["Eating-Out"],
            amount=Decimal(randint(60, 120)), type="outflow",
            method="card", merchant="Takeaway", note=None, date=d
        )

print("Seeded. Demo X-User-Id:", user_id)
