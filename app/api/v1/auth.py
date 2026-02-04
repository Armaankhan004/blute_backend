from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import OAuth2PasswordRequestForm

from app.core.database import get_db
from app.core.config import settings
from app.core.security import create_access_token, create_refresh_token
from app.services.auth_service import auth_service
from app.schemas.auth import RegisterRequest, LoginRequest, OtpRequest, OtpVerifyRequest, VerifyOtpResponse
from app.schemas.core import Token, ResponseModel

router = APIRouter()

@router.post("/register", response_model=ResponseModel)
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db)
) -> Any:
    user = await auth_service.register_user(db, data)
    return {"message": "User registered successfully", "data": {"id": user.id}}

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
) -> Any:
    # OAuth2PasswordRequestForm expects username, but we use email
    user = await auth_service.authenticate_user(
        db, LoginRequest(email=form_data.username, password=form_data.password)
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "access_token": create_access_token(user.id, expires_delta=access_token_expires),
        "refresh_token": create_refresh_token(user.id),
        "token_type": "bearer",
    }

@router.post("/request-otp", response_model=ResponseModel)
async def request_otp(
    data: OtpRequest,
    db: AsyncSession = Depends(get_db)
) -> Any:
    from app.services.otp_service import otp_service
    await otp_service.create_otp(db, data.phone_number)
    return {"message": "OTP sent successfully"}

@router.post("/verify-otp", response_model=VerifyOtpResponse)
async def verify_otp(
    data: OtpVerifyRequest,
    db: AsyncSession = Depends(get_db)
) -> Any:
    from app.services.otp_service import otp_service
    # 1. Verify OTP
    is_valid = await otp_service.verify_otp(db, data.phone_number, data.otp)
    if not is_valid:
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP or OTP expired",
        )
    
    # 2. Check if user exists
    from app.crud import user as user_crud
    existing_user = await user_crud.user.get_by_phone(db, phone=data.phone_number)
    
    user_exists = True
    user = existing_user
    
    if not existing_user:
        user_exists = False
        # Create new user for phone login convenience
        from app.models.user import User
        from app.crud.user import generate_referral_code
        
        referral_code = await generate_referral_code(db)
        user = User(
            phone_number=data.phone_number, 
            is_active=True, 
            is_verified=True,
            referral_code=referral_code
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    # 3. Generate Tokens
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "exists": user_exists,
        "access_token": create_access_token(user.id, expires_delta=access_token_expires),
        "refresh_token": create_refresh_token(user.id),
        "token_type": "bearer",
        "phone_number": data.phone_number
    }
