from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from .db import Base, engine
from . import models
from .routers import users, categories, transactions, goals, insights, tips_router

app = FastAPI(title="S-stash API", version="0.1.0")

# Allow local dev UI + a deploy-time origin from env
allowed_origins = {
    "http://localhost:5173",
    "http://127.0.0.1:5173",
}
env_origin = os.getenv("FRONTEND_ORIGIN", "").strip()
if env_origin:
    allowed_origins.add(env_origin)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(allowed_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# create tables on startup for dev
models.Base.metadata.create_all(bind=engine)

app.include_router(users.router)
app.include_router(categories.router)
app.include_router(transactions.router)
app.include_router(goals.router)
app.include_router(insights.router)
app.include_router(tips_router.router)

@app.get("/")
def root():
    return {"ok": True, "service": "s-stash"}

