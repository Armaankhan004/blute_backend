from typing import List, Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.gig import GigResponse, GigCreate, GigBookingResponse
from app.crud.gig import gig as gig_crud

router = APIRouter()

@router.get("/", response_model=List[GigResponse])
async def read_gigs(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Retrieve active gigs.
    """
    gigs = await gig_crud.get_active_gigs(db, skip=skip, limit=limit)
    return gigs

@router.post("/", response_model=GigResponse)
async def create_gig(
    gig_in: GigCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Create a new gig. (Ideally restrict to admin in future)
    """
    # For now, any authenticated user can create a gig for demo purposes
    # In real app, check for admin privileges
    gig = await gig_crud.create(db, obj_in=gig_in)
    return gig

@router.post("/{gig_id}/book", response_model=GigBookingResponse)
async def book_gig(
    gig_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Book a gig for the current user.
    """
    # Check if already booked
    existing_booking = await gig_crud.get_booking_by_user_and_gig(db, user_id=current_user.id, gig_id=gig_id)
    if existing_booking:
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already booked this gig",
        )

    booking = await gig_crud.book_gig(db, gig_id=gig_id, user_id=current_user.id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Gig not found or no slots available",
        )
    return booking

@router.get("/my-bookings", response_model=List[GigBookingResponse])
async def read_my_bookings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Retrieve current user's booked gigs.
    """
    bookings = await gig_crud.get_user_bookings(db, user_id=current_user.id)
    return bookings
