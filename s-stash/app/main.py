from fastapi import FastAPI
from .db import Base, engine
from . import models
from .routers import users, categories, transactions, goals, insights, tips_router

# create tables on startup for dev
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="S-stash API", version="0.1.0")

app.include_router(users.router)
app.include_router(categories.router)
app.include_router(transactions.router)
app.include_router(goals.router)
app.include_router(insights.router)
app.include_router(tips_router.router)

@app.get("/")
def root():
    return {"ok": True, "service": "s-stash"}
