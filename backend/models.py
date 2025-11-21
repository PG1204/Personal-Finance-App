from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

# User Models
class UserBase(BaseModel):
    email: EmailStr
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    address: Optional[Dict[str, Any]] = None
    income: Optional[float] = None
    employment_status: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    address: Optional[Dict[str, Any]] = None
    income: Optional[float] = None
    employment_status: Optional[str] = None

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Authentication Models
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

# Transaction Models
class TransactionBase(BaseModel):
    amount: float
    description: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    merchant: Optional[str] = None
    date: datetime
    account_type: Optional[str] = None
    is_recurring: bool = False
    recurring_frequency: Optional[str] = None

class TransactionCreate(TransactionBase):
    pass

class Transaction(TransactionBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Budget Models
class BudgetBase(BaseModel):
    category: str
    amount: float
    period: str = "monthly"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class BudgetCreate(BudgetBase):
    pass

class Budget(BudgetBase):
    id: int
    user_id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Savings Goal Models
class SavingsGoalBase(BaseModel):
    name: str
    target_amount: float
    target_date: Optional[datetime] = None
    monthly_contribution: Optional[float] = None
    is_automated: bool = False

class SavingsGoalCreate(SavingsGoalBase):
    pass

class SavingsGoal(SavingsGoalBase):
    id: int
    user_id: int
    current_amount: float
    is_completed: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Mood Entry Models
class MoodEntryBase(BaseModel):
    mood_score: int  # 1-10
    stress_level: Optional[int] = None  # 1-10
    financial_notes: Optional[str] = None

class MoodEntryCreate(MoodEntryBase):
    pass

class MoodEntry(MoodEntryBase):
    id: int
    user_id: int
    sentiment_score: Optional[float] = None
    date: datetime
    created_at: datetime

    class Config:
        from_attributes = True

# Government Program Models
class GovernmentProgramBase(BaseModel):
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    eligibility_criteria: Optional[Dict[str, Any]] = None
    application_url: Optional[str] = None
    contact_info: Optional[Dict[str, Any]] = None
    location_restrictions: Optional[Dict[str, Any]] = None
    income_limits: Optional[Dict[str, Any]] = None

class GovernmentProgramCreate(GovernmentProgramBase):
    pass

class GovernmentProgram(GovernmentProgramBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class UserGovernmentProgram(BaseModel):
    id: int
    user_id: int
    program_id: int
    eligibility_score: Optional[float] = None
    is_applied: bool
    application_date: Optional[datetime] = None
    status: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Local Insight Models
class LocalInsightBase(BaseModel):
    location: str
    category: str
    data: Dict[str, Any]
    source: Optional[str] = None

class LocalInsightCreate(LocalInsightBase):
    pass

class LocalInsight(LocalInsightBase):
    id: int
    date: datetime
    is_active: bool

    class Config:
        from_attributes = True

# Dashboard Models
class DashboardSummary(BaseModel):
    total_income: float
    total_expenses: float
    net_worth: float
    monthly_budget_status: Dict[str, Any]
    savings_goals_progress: List[Dict[str, Any]]
    recent_transactions: List[Dict[str, Any]]
    mood_trend: Optional[Dict[str, Any]] = None
    local_insights: Optional[List[LocalInsight]] = None
    government_programs: Optional[List[UserGovernmentProgram]] = None

# AI Coach Models
class ChatMessage(BaseModel):
    message: str
    timestamp: Optional[datetime] = None

class AIResponse(BaseModel):
    response: str
    suggestions: Optional[List[str]] = None
    related_insights: Optional[Dict[str, Any]] = None
    timestamp: datetime

# Analytics Models
class SpendingAnalytics(BaseModel):
    category_breakdown: Dict[str, float]
    monthly_trends: List[Dict[str, Any]]
    top_merchants: List[Dict[str, Any]]
    recurring_expenses: List[Dict[str, Any]]

class FinancialHealthScore(BaseModel):
    overall_score: int  # 1-100
    budget_adherence: int
    savings_rate: int
    debt_to_income: int
    emergency_fund: int
    recommendations: List[str]

