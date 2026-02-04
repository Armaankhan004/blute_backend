from typing import Optional
from uuid import UUID
import string
import random
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate

async def generate_referral_code(db: AsyncSession) -> str:
    """Generate a unique 8-character referral code."""
    while True:
        # Generate random 8-character code (uppercase letters and numbers)
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        # Check if code already exists
        result = await db.execute(select(User).filter(User.referral_code == code))
        if not result.scalars().first():
            return code

class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    async def get(self, db: AsyncSession, id: UUID) -> Optional[User]:
        print(f"DEBUG: CRUDUser.get called for {id}")
        from sqlalchemy.orm import selectinload
        try:
            result = await db.execute(
                select(User)
                .options(
                    selectinload(User.profile),
                    selectinload(User.bank_details),
                    selectinload(User.auth_credential),
                    selectinload(User.bookings)
                )
                .filter(User.id == id)
            )
            print("DEBUG: Query executed")
            user_obj = result.scalars().first()
            
            if user_obj:
                # Calculate total bookings (all statuses: BOOKED, COMPLETED, CANCELLED)
                gigs_completed = len(user_obj.bookings)
                user_obj.gigs_completed = gigs_completed
                
            return user_obj
        except Exception as e:
            print(f"DEBUG: Error in CRUDUser.get: {e}")
            raise e

    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[User]:
        result = await db.execute(select(User).filter(User.email == email))
        return result.scalars().first()

    async def get_by_phone(self, db: AsyncSession, *, phone: str) -> Optional[User]:
        result = await db.execute(select(User).filter(User.phone_number == phone))
        return result.scalars().first()
    
    async def get_by_referral_code(self, db: AsyncSession, *, code: str) -> Optional[User]:
        result = await db.execute(select(User).filter(User.referral_code == code))
        return result.scalars().first()

user = CRUDUser(User)
