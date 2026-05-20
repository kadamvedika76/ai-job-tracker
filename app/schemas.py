from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: str
    created_at: datetime
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class ApplicationCreate(BaseModel):
    company: str
    role: str
    status: str = "applied"
    jd_link: Optional[str] = None
    jd_text: Optional[str] = None
    notes: Optional[str] = None

class ApplicationUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None

class ApplicationOut(BaseModel):
    id: int
    company: str
    role: str
    status: str
    jd_link: Optional[str]
    notes: Optional[str]
    ai_fit_score: Optional[int]
    ai_analysis: Optional[str]
    applied_at: datetime
    class Config:
        from_attributes = True

class AnalyseRequest(BaseModel):
    resume_text: str
    application_id: int