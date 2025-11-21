
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext

app = FastAPI()

# In-memory user store for demo (replace with your DB)
users_db = {}

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class SignupRequest(BaseModel):
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

@app.post("/api/signup")
async def signup(data: SignupRequest):
    email = data.email.lower()
    if email in users_db:
        raise HTTPException(status_code=400, detail="User already exists")
    hashed_password = pwd_context.hash(data.password)
    users_db[email] = {"email": email, "hashed_password": hashed_password}
    return {"email": email}

@app.post("/api/auth/login")
async def login(data: LoginRequest):
    email = data.email.lower()
    user = users_db.get(email)
    if not user or not pwd_context.verify(data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"id": email, "email": email}
