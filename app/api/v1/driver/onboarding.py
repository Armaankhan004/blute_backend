from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.profile import UserProfile
from app.models.bank import BankDetails
from app.schemas.profile import ProfileCreate, ProfileResponse
from app.schemas.bank import BankCreate, BankResponse
from app.schemas.core import ResponseModel

router = APIRouter()

@router.post("/profile", response_model=ResponseModel)
async def create_profile(
    data: ProfileCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    # Check if exists
    result = await db.execute(select(UserProfile).filter(UserProfile.user_id == current_user.id))
    profile = result.scalars().first()
    
    if profile:
        for k, v in data.dict(exclude_unset=True).items():
            if k == 'email':
                # Update user email
                current_user.email = v
                db.add(current_user)
            else:
                setattr(profile, k, v)
    else:
        # separate email from profile data
        profile_data = data.dict()
        email = profile_data.pop('email', None)
        
        if email:
            current_user.email = email
            db.add(current_user)
            
        profile = UserProfile(user_id=current_user.id, **profile_data)
        db.add(profile)
    
    await db.commit()
    return {"message": "Profile updated successfully"}

@router.post("/bank", response_model=ResponseModel)
async def create_bank_details(
    data: BankCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(BankDetails).filter(BankDetails.user_id == current_user.id))
    bank = result.scalars().first()
    
    if bank:
        for k, v in data.dict(exclude_unset=True).items():
            setattr(bank, k, v)
    else:
        bank = BankDetails(user_id=current_user.id, **data.dict())
        db.add(bank)

    await db.commit()
    return {"message": "Bank details updated successfully"}
