from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import Base, engine
from . import models
from .routers import users, categories, transactions, goals, insights, tips_router

# create tables on startup for dev
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="S-stash API", version="0.1.0")

# Enable CORS for frontend (React Vite runs on 5173 by default)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(users.router)
app.include_router(categories.router)
app.include_router(transactions.router)
app.include_router(goals.router)
app.include_router(insights.router)
app.include_router(tips_router.router)

@app.get("/")
def root():
    return {"ok": True, "service": "s-stash"}

