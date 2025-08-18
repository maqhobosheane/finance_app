from pydantic import BaseModel, EmailStr, Field
from datetime import date
from typing import Optional, List

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    
class CategoryUpdate(BaseModel):
    name: str | None = None
    monthly_budget: float | None = None
    is_fixed: bool | None = None

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    class Config:
        from_attributes = True

class CategoryCreate(BaseModel):
    name: str
    monthly_budget: float = Field(ge=0)
    is_fixed: bool = False

class CategoryOut(BaseModel):
    id: int
    name: str
    monthly_budget: float
    is_fixed: bool
    class Config:
        from_attributes = True

class TransactionCreate(BaseModel):
    account_id: Optional[int] = None
    category_id: Optional[int] = None
    amount: float
    type: str  # inflow or outflow
    method: str = "card"
    merchant: Optional[str] = None
    note: Optional[str] = None
    date: date

class TransactionOut(BaseModel):
    id: int
    account_id: Optional[int]
    category_id: Optional[int]
    amount: float
    type: str
    method: str
    merchant: Optional[str]
    note: Optional[str]
    date: date
    class Config:
        from_attributes = True

class GoalCreate(BaseModel):
    name: str
    target_amount: float
    start_date: date
    end_date: Optional[date] = None

class GoalOut(BaseModel):
    id: int
    name: str
    target_amount: float
    saved_amount: float
    start_date: date
    end_date: Optional[date]
    status: str
    class Config:
        from_attributes = True

class TipOut(BaseModel):
    message: str
    actions: list

class InsightOut(BaseModel):
    week_start: date
    week_end: date
    total_outflow: float
    top_categories: List[dict]
    avg_spend_per_day: float
    overspend_days: int
    volatility_flags: List[str]
