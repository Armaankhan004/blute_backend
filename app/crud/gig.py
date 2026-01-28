from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.gig import Gig, GigBooking
from app.schemas.gig import GigCreate, GigUpdate, GigBookingCreate

class CRUDGig(CRUDBase[Gig, GigCreate, GigUpdate]):
    async def get_active_gigs(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Gig]:
        query = select(self.model).filter(self.model.is_active == True).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    async def get_booking_by_user_and_gig(self, db: AsyncSession, user_id: UUID, gig_id: UUID) -> Optional[GigBooking]:
        query = select(GigBooking).filter(GigBooking.user_id == user_id, GigBooking.gig_id == gig_id)
        result = await db.execute(query)
        return result.scalars().first()

    async def book_gig(self, db: AsyncSession, gig_id: UUID, user_id: UUID) -> Optional[GigBooking]:
        # check if gig exists
        gig = await self.get(db, gig_id)
        if not gig:
            return None
        
        # Check availability
        if gig.booked_slots >= gig.total_slots:
            return None # Full
            
        # Create booking
        booking = GigBooking(user_id=user_id, gig_id=gig_id, status="BOOKED")
        db.add(booking)
        
        # Update slot count atomic increment would be better but simple read-modify-write for now
        gig.booked_slots += 1
        db.add(gig)
        
        await db.commit()
        await db.refresh(booking)
        return booking

    async def get_user_bookings(self, db: AsyncSession, user_id: UUID) -> List[GigBooking]:
        query = select(GigBooking).options(selectinload(GigBooking.gig)).filter(GigBooking.user_id == user_id)
        result = await db.execute(query)
        return result.scalars().all()


gig = CRUDGig(Gig)
