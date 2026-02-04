from typing import Any
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.user import User
from app.models.gig import GigBooking
from app.schemas.user import UserResponse
from app.core.dependencies import get_current_user

router = APIRouter()

@router.get("/me", response_model=UserResponse)
async def read_user_me(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Any:
    # Calculate monthly gigs count (total booked/attended)
    now = datetime.utcnow()
    month_start = datetime(now.year, now.month, 1)

    result = await db.execute(
        select(func.count(GigBooking.id))
        .filter(
            GigBooking.user_id == current_user.id,
            GigBooking.created_at >= month_start
        )
    )
    monthly_count = result.scalar()

    # Calculate specific monthly counts
    # Booked (all current month bookings)
    # Note: Using different names to match what the user wants: booked/completed/cancelled
    
    # Booked
    result = await db.execute(
        select(func.count(GigBooking.id))
        .filter(
            GigBooking.user_id == current_user.id,
            GigBooking.created_at >= month_start,
            GigBooking.status == "BOOKED"
        )
    )
    monthly_booked = result.scalar()

    # Completed
    result = await db.execute(
        select(func.count(GigBooking.id))
        .filter(
            GigBooking.user_id == current_user.id,
            GigBooking.created_at >= month_start,
            GigBooking.status == "COMPLETED"
        )
    )
    monthly_completed = result.scalar()

    # Cancelled
    result = await db.execute(
        select(func.count(GigBooking.id))
        .filter(
            GigBooking.user_id == current_user.id,
            GigBooking.created_at >= month_start,
            GigBooking.status == "CANCELLED"
        )
    )
    monthly_cancelled = result.scalar()
    
    # Return as response schema
    user_data = UserResponse.from_orm(current_user)
    user_data.monthly_gigs_count = monthly_count or 0
    user_data.monthly_booked_count = monthly_booked or 0
    user_data.monthly_completed_count = monthly_completed or 0
    user_data.monthly_cancelled_count = monthly_cancelled or 0
    
    return user_data
