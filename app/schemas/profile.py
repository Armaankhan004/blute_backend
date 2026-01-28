from pydantic import BaseModel
from typing import Optional
from datetime import date

class ProfileBase(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    dob: Optional[date] = None
    address: Optional[str] = None
    locality: Optional[str] = None
    education_qualification: Optional[str] = None
    onboarding_step: Optional[str] = None

class ProfileCreate(ProfileBase):
    email: Optional[str] = None

class ProfileUpdate(ProfileBase):
    pass

class ProfileResponse(ProfileBase):
    class Config:
        from_attributes = True
