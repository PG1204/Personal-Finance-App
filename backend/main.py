from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import timedelta
import os

from database import get_db, create_tables, User
from models import (
    UserCreate, User as UserModel, LoginRequest, Token,
    TransactionCreate, Transaction, BudgetCreate, Budget,
    SavingsGoalCreate, SavingsGoal, MoodEntryCreate, MoodEntry,
    DashboardSummary, ChatMessage, AIResponse, SpendingAnalytics,
    FinancialHealthScore
)
from auth import (
    get_password_hash, authenticate_user, create_access_token,
    get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
)

# Create FastAPI app
app = FastAPI(
    title="Financial Wellness+ API",
    description="AI-powered personal finance management with local insights and government program matching",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables on startup
@app.on_event("startup")
async def startup_event():
    create_tables()

# Health check endpoint
@app.get("/ping")
def ping():
    return {"status": "ok", "message": "Financial Wellness+ API is running"}

# Authentication endpoints
@app.post("/api/auth/signup", response_model=UserModel)
async def signup(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        phone=user_data.phone,
        date_of_birth=user_data.date_of_birth,
        address=user_data.address,
        income=user_data.income,
        employment_status=user_data.employment_status
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

@app.post("/api/auth/login", response_model=Token)
async def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate user and return access token."""
    user = authenticate_user(db, login_data.email, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/auth/me", response_model=UserModel)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information."""
    return current_user

# Transaction endpoints
@app.post("/api/transactions", response_model=Transaction)
async def create_transaction(
    transaction_data: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new transaction."""
    db_transaction = Transaction(
        **transaction_data.dict(),
        user_id=current_user.id
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction

@app.get("/api/transactions", response_model=list[Transaction])
async def get_transactions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    """Get user's transactions."""
    transactions = db.query(Transaction).filter(
        Transaction.user_id == current_user.id
    ).offset(offset).limit(limit).all()
    return transactions

# Budget endpoints
@app.post("/api/budgets", response_model=Budget)
async def create_budget(
    budget_data: BudgetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new budget."""
    db_budget = Budget(
        **budget_data.dict(),
        user_id=current_user.id
    )
    db.add(db_budget)
    db.commit()
    db.refresh(db_budget)
    return db_budget

@app.get("/api/budgets", response_model=list[Budget])
async def get_budgets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's budgets."""
    budgets = db.query(Budget).filter(
        Budget.user_id == current_user.id,
        Budget.is_active == True
    ).all()
    return budgets

# Savings goals endpoints
@app.post("/api/savings-goals", response_model=SavingsGoal)
async def create_savings_goal(
    goal_data: SavingsGoalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new savings goal."""
    db_goal = SavingsGoal(
        **goal_data.dict(),
        user_id=current_user.id
    )
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    return db_goal

@app.get("/api/savings-goals", response_model=list[SavingsGoal])
async def get_savings_goals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's savings goals."""
    goals = db.query(SavingsGoal).filter(
        SavingsGoal.user_id == current_user.id,
        SavingsGoal.is_completed == False
    ).all()
    return goals

# Mood tracking endpoints
@app.post("/api/mood-entries", response_model=MoodEntry)
async def create_mood_entry(
    mood_data: MoodEntryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new mood entry."""
    db_mood = MoodEntry(
        **mood_data.dict(),
        user_id=current_user.id
    )
    db.add(db_mood)
    db.commit()
    db.refresh(db_mood)
    return db_mood

@app.get("/api/mood-entries", response_model=list[MoodEntry])
async def get_mood_entries(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 30
):
    """Get user's mood entries."""
    entries = db.query(MoodEntry).filter(
        MoodEntry.user_id == current_user.id
    ).order_by(MoodEntry.date.desc()).limit(limit).all()
    return entries

# Dashboard endpoint
@app.get("/api/dashboard", response_model=DashboardSummary)
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard summary data."""
    # This is a simplified version - in production, you'd have more complex calculations
    from database import Transaction, Budget, SavingsGoal, MoodEntry
    
    # Get recent transactions
    recent_transactions = db.query(Transaction).filter(
        Transaction.user_id == current_user.id
    ).order_by(Transaction.date.desc()).limit(10).all()
    
    # Get active budgets
    budgets = db.query(Budget).filter(
        Budget.user_id == current_user.id,
        Budget.is_active == True
    ).all()
    
    # Get savings goals
    savings_goals = db.query(SavingsGoal).filter(
        SavingsGoal.user_id == current_user.id,
        SavingsGoal.is_completed == False
    ).all()
    
    # Calculate basic financial metrics
    total_income = sum(t.amount for t in recent_transactions if t.amount > 0)
    total_expenses = abs(sum(t.amount for t in recent_transactions if t.amount < 0))
    net_worth = total_income - total_expenses
    
    # Budget status (simplified)
    budget_status = {}
    for budget in budgets:
        spent = abs(sum(t.amount for t in recent_transactions 
                       if t.amount < 0 and t.category == budget.category))
        budget_status[budget.category] = {
            "budgeted": budget.amount,
            "spent": spent,
            "remaining": budget.amount - spent,
            "percentage": (spent / budget.amount * 100) if budget.amount > 0 else 0
        }
    
    # Savings goals progress
    goals_progress = []
    for goal in savings_goals:
        progress = (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0
        goals_progress.append({
            "name": goal.name,
            "current": goal.current_amount,
            "target": goal.target_amount,
            "progress": progress
        })
    
    # Convert transactions to the format expected by frontend
    recent_transactions_formatted = [
        {
            "id": t.id,
            "amount": t.amount,
            "description": t.description or "No description",
            "category": t.category or "Uncategorized",
            "date": t.date.isoformat()
        }
        for t in recent_transactions
    ]
    
    return DashboardSummary(
        total_income=total_income,
        total_expenses=total_expenses,
        net_worth=net_worth,
        monthly_budget_status=budget_status,
        savings_goals_progress=goals_progress,
        recent_transactions=recent_transactions_formatted,
        mood_trend=None,  # Will be implemented later
        local_insights=None,  # Will be implemented later
        government_programs=None  # Will be implemented later
    )

# AI Coach endpoint
@app.post("/api/ai-coach/chat", response_model=AIResponse)
async def chat_with_ai_coach(
    message: ChatMessage,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Chat with AI Financial Coach."""
    from ai_coach import ai_coach
    
    # Analyze user's financial data
    user_context = ai_coach.analyze_user_financial_data(db, current_user)
    
    # Generate AI response
    ai_response = await ai_coach.generate_response(message.message, user_context)
    
    return AIResponse(**ai_response)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
