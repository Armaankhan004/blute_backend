from typing import Optional
from uuid import UUID
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate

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
                    selectinload(User.auth_credential)
                )
                .filter(User.id == id)
            )
            print("DEBUG: Query executed")
            return result.scalars().first()
        except Exception as e:
            print(f"DEBUG: Error in CRUDUser.get: {e}")
            raise e

    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[User]:
        result = await db.execute(select(User).filter(User.email == email))
        return result.scalars().first()

    async def get_by_phone(self, db: AsyncSession, *, phone: str) -> Optional[User]:
        result = await db.execute(select(User).filter(User.phone_number == phone))
        return result.scalars().first()

user = CRUDUser(User)
