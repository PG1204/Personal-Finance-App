from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

# Database URL - using SQLite for development, PostgreSQL for production
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./finance_app.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    first_name = Column(String)
    last_name = Column(String)
    phone = Column(String)
    date_of_birth = Column(DateTime)
    address = Column(JSON)  # Store address as JSON
    income = Column(Float)
    employment_status = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    transactions = relationship("Transaction", back_populates="user")
    budgets = relationship("Budget", back_populates="user")
    savings_goals = relationship("SavingsGoal", back_populates="user")
    mood_entries = relationship("MoodEntry", back_populates="user")
    government_programs = relationship("UserGovernmentProgram", back_populates="user")

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Float, nullable=False)
    description = Column(String)
    category = Column(String)  # food, transportation, entertainment, etc.
    subcategory = Column(String)  # groceries, gas, movies, etc.
    merchant = Column(String)
    date = Column(DateTime, nullable=False)
    account_type = Column(String)  # checking, savings, credit, etc.
    is_recurring = Column(Boolean, default=False)
    recurring_frequency = Column(String)  # monthly, weekly, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="transactions")

class Budget(Base):
    __tablename__ = "budgets"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    category = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    period = Column(String, default="monthly")  # monthly, weekly, yearly
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="budgets")

class SavingsGoal(Base):
    __tablename__ = "savings_goals"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String, nullable=False)
    target_amount = Column(Float, nullable=False)
    current_amount = Column(Float, default=0.0)
    target_date = Column(DateTime)
    monthly_contribution = Column(Float)
    is_automated = Column(Boolean, default=False)
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="savings_goals")

class MoodEntry(Base):
    __tablename__ = "mood_entries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    mood_score = Column(Integer, nullable=False)  # 1-10 scale
    stress_level = Column(Integer)  # 1-10 scale
    financial_notes = Column(Text)
    sentiment_score = Column(Float)  # AI-generated sentiment analysis
    date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="mood_entries")

class GovernmentProgram(Base):
    __tablename__ = "government_programs"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    category = Column(String)  # housing, food, healthcare, etc.
    eligibility_criteria = Column(JSON)  # Store criteria as JSON
    application_url = Column(String)
    contact_info = Column(JSON)
    location_restrictions = Column(JSON)  # State, city restrictions
    income_limits = Column(JSON)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user_programs = relationship("UserGovernmentProgram", back_populates="program")

class UserGovernmentProgram(Base):
    __tablename__ = "user_government_programs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    program_id = Column(Integer, ForeignKey("government_programs.id"))
    eligibility_score = Column(Float)  # 0-1 score of eligibility
    is_applied = Column(Boolean, default=False)
    application_date = Column(DateTime)
    status = Column(String)  # eligible, applied, approved, denied
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="government_programs")
    program = relationship("GovernmentProgram", back_populates="user_programs")

class LocalInsight(Base):
    __tablename__ = "local_insights"
    
    id = Column(Integer, primary_key=True, index=True)
    location = Column(String, nullable=False)  # City, state, zip code
    category = Column(String, nullable=False)  # cost_of_living, deals, trends
    data = Column(JSON)  # Store insight data as JSON
    source = Column(String)  # API source or data provider
    date = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

# Create all tables
def create_tables():
    Base.metadata.create_all(bind=engine)

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
