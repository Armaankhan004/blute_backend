from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.crud import user as user_crud
from app.models.auth import AuthCredential
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest
from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token
from sqlalchemy.future import select

class AuthService:
    async def register_user(self, db: AsyncSession, register_data: RegisterRequest):
        # Check if user exists
        existing_user = await user_crud.user.get_by_email(db, email=register_data.email)
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Create User
        new_user = User(
            email=register_data.email,
            phone_number=register_data.phone_number,
            is_active=True
        )
        db.add(new_user)
        await db.flush() # flush to get ID
        
        # Create Auth Credentials
        hashed_password = get_password_hash(register_data.password)
        auth_cred = AuthCredential(
            user_id=new_user.id,
            password_hash=hashed_password
        )
        db.add(auth_cred)
        await db.commit()
        await db.refresh(new_user)
        return new_user

    async def authenticate_user(self, db: AsyncSession, login_data: LoginRequest):
        user = await user_crud.user.get_by_email(db, email=login_data.email)
        if not user:
            return None
        
        # Fetch credentials
        result = await db.execute(select(AuthCredential).filter(AuthCredential.user_id == user.id))
        auth_cred = result.scalars().first()
        
        if not auth_cred or not verify_password(login_data.password, auth_cred.password_hash):
            return None
            
        return user

auth_service = AuthService()
