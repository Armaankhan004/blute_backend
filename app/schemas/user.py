from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.schemas.profile import ProfileResponse

class UserBase(BaseModel):
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    is_active: bool = True
    is_verified: bool = False

class UserCreate(UserBase):
    pass

class UserUpdate(UserBase):
    pass

class UserResponse(UserBase):
    id: UUID
    updated_at: Optional[datetime]
    profile: Optional[ProfileResponse] = None
    referral_code: str
    subscription_coins: int = 0
    earned_coins: int = 0
    gigs_completed: int = 0
    monthly_gigs_count: int = 0
    monthly_booked_count: int = 0
    monthly_completed_count: int = 0
    monthly_cancelled_count: int = 0
    # Avoid circular import issues by using forward ref or ignoring for now if not strictly needed in /me
    # But for completeness:
    # bookings: List[GigBookingResponse] = [] 
    
    class Config:
        from_attributes = True
