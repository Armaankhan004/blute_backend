from typing import Any, List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.gig import gig as crud_gig
from app.schemas.gig import GigResponse, GigCreate, GigUpdate, GigBookingResponse
from app.core.dependencies import get_current_user, get_current_user_optional, get_db
from app.models.user import User

router = APIRouter()

@router.get("/", response_model=List[GigResponse])
async def read_gigs(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    platform: Optional[List[str]] = Query(None),
    location: Optional[List[str]] = Query(None),
    shift: Optional[str] = None,
    date: Optional[str] = None,
    min_earnings: Optional[int] = None,
    max_earnings: Optional[int] = None,
    sort_by: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> Any:
    """
    Retrieve active gigs with optional search, filtering, and sorting.
    
    Query Parameters:
    - search: Search term for platform, title, or location
    - platform: Filter by platform name (can be multiple)
    - location: Filter by location (can be multiple)
    - shift: Filter by shift (day or night)
    - sort_by: Sort options - time_asc, time_desc, slots_available
    """
    # Use search and filter if any parameters provided
    if search or platform or location or shift or sort_by:
        gigs = await crud_gig.search_and_filter_gigs(
            db,
            search=search,
            platform=platform,
            location=location,
            shift=shift,
            date=date,
            min_earnings=min_earnings,
            max_earnings=max_earnings,
            sort_by=sort_by,
            skip=skip,
            limit=limit
        )
    else:
        gigs = await crud_gig.get_active_gigs(db, skip=skip, limit=limit)
    
    # Get user's active bookings (only BOOKED status) to mark which gigs are already booked
    booked_gig_ids = set()
    if current_user:
        user_bookings = await crud_gig.get_user_bookings(db, user_id=current_user.id, status="BOOKED")
        booked_gig_ids = {booking.gig_id for booking in user_bookings}
    
    # Convert to response models and set is_booked flag
    gig_responses = []
    for gig in gigs:
        gig_dict = GigResponse.model_validate(gig).model_dump()
        gig_dict['is_booked_by_current_user'] = gig.id in booked_gig_ids
        gig_responses.append(GigResponse(**gig_dict))
    
    return gig_responses

@router.get("/platforms", response_model=List[str])
async def get_platforms(
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> Any:
    """
    Get unique platforms from active gigs.
    """
    platforms = await crud_gig.get_unique_platforms(db)
    return platforms

@router.get("/locations", response_model=List[str])
async def get_locations(
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
) -> Any:
    """
    Get unique locations from active gigs.
    """
    locations = await crud_gig.get_unique_locations(db)
    return locations

@router.post("/", response_model=GigResponse)
async def create_gig(
    gig_in: GigCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Create a new crud_gig. (Ideally restrict to admin in future)
    """
    # For now, any authenticated user can create a gig for demo purposes
    # In real app, check for admin privileges
    gig = await crud_gig.create(db, obj_in=gig_in)
    return gig

@router.post("/{gig_id}/book", response_model=GigBookingResponse)
async def book_gig(
    gig_id: UUID,
    slot: str = None, # Optional query param
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Book a gig for the current user.
    """
    # Check if already booked (only active BOOKED status prevents rebooking)
    existing_booking = await crud_gig.get_booking_by_user_and_gig(db, user_id=current_user.id, gig_id=gig_id)
    if existing_booking and existing_booking.status == "BOOKED":
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already booked this gig",
        )

    # Check for sufficient Blute Coins (Subscription + Earned)
    total_coins = current_user.subscription_coins + current_user.earned_coins
    if total_coins < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient Blute Coins. Upgrade your plan or upload screenshots to earn more.",
        )

    # Deduct 1 Blute Coin - Prioritize Subscription Coins
    if current_user.subscription_coins > 0:
        current_user.subscription_coins -= 1
    else:
        current_user.earned_coins -= 1
        
    db.add(current_user)
    
    # Attempt to book
    booking = await crud_gig.book_gig(db, gig_id=gig_id, user_id=current_user.id, slot=slot)
    
    if not booking:
        # If booking failed (e.g. full), allow implicit rollback or we should ideally manual rollback if session not closed
        # But since we raise exception here, FastAPI/Starlette dependencies usually handle clean up.
        # However, since book_gig commits inside, if it returns None it meant it didn't commit.
        # But our local change to current_user is still in session.
        # Raising HTTPException will cause the session to be closed/rolled back.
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
    bookings = await crud_gig.get_user_bookings(db, user_id=current_user.id)
    return bookings
