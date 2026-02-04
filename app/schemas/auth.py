from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    phone_number: str

class OtpRequest(BaseModel):
    phone_number: str

class OtpVerifyRequest(BaseModel):
    phone_number: str
    otp: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class VerifyOtpResponse(BaseModel):
    exists: bool
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    token_type: Optional[str] = None
    phone_number: Optional[str] = None
