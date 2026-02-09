from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, or_
from sqlalchemy.orm import selectinload

from app.crud.base import CRUDBase
from app.models.gig import Gig, GigBooking
from app.schemas.gig import GigCreate, GigUpdate, GigBookingCreate

from datetime import datetime, timedelta

class CRUDGig(CRUDBase[Gig, GigCreate, GigUpdate]):
    async def get_active_gigs(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Gig]:
        # Filter gigs that are active AND (end_time > now - 12 hours)
        cutoff_time = datetime.now() - timedelta(hours=12)
        query = select(Gig).filter(Gig.is_active == True, Gig.end_time >= cutoff_time).offset(skip).limit(limit)
        result = await db.execute(query)
        return list(result.scalars().all())
    
    async def search_and_filter_gigs(
        self,
        db: AsyncSession,
        search: Optional[str] = None,
        platform: Optional[List[str]] = None,
        location: Optional[List[str]] = None,
        shift: Optional[str] = None,
        date: Optional[str] = None,
        min_earnings: Optional[int] = None,
        max_earnings: Optional[int] = None,
        sort_by: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Gig]:
        """Search and filter gigs with optional sorting."""
        cutoff_time = datetime.now() - timedelta(hours=12)
        query = select(Gig).filter(Gig.is_active == True, Gig.end_time >= cutoff_time)
        
        # Search across platform, title, location
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Gig.platform.ilike(search_term),
                    Gig.title.ilike(search_term),
                    Gig.location.ilike(search_term)
                )
            )
        
        # Filter by platform (support list)
        if platform:
            # If platform is a list, use IN clause with ilike-ish logic?
            # Creating OR conditions for case-insensitive matching
            conditions = [Gig.platform.ilike(f"%{p}%") for p in platform]
            query = query.filter(or_(*conditions))
        
        # Filter by location (support list)
        if location:
            conditions = [Gig.location.ilike(f"%{l}%") for l in location]
            query = query.filter(or_(*conditions))
        
        if date:
            try:
                filter_date = datetime.strptime(date, '%Y-%m-%d').date()
                # Filter by start_time on that day (ignoring time)
                # Since start_time is datetime, we can check date part or range
                # Using range is often more index-friendly
                next_day = filter_date + timedelta(days=1)
                query = query.filter(Gig.start_time >= filter_date, Gig.start_time < next_day)
            except ValueError:
                pass # Ignore invalid date format

        # Execute query and get results
        query = query.offset(skip).limit(limit)
        result = await db.execute(query)
        gigs = list(result.scalars().all())
        
        # Filter by shift (day: 6 AM - 6 PM, night: 6 PM - 6 AM)
        if shift:
            filtered_gigs = []
            for gig in gigs:
                gig_hour = gig.start_time.hour
                if shift == 'day' and 6 <= gig_hour < 18:
                    filtered_gigs.append(gig)
                elif shift == 'night' and (gig_hour >= 18 or gig_hour < 6):
                    filtered_gigs.append(gig)
            gigs = filtered_gigs
        
        # Filter by earnings range (parse string like "₹400 - ₹600")
        if min_earnings is not None or max_earnings is not None:
            filtered_gigs = []
            for gig in gigs:
                if gig.earnings:
                    try:
                        # Remove ₹ symbol and extract numbers
                        earnings_str = gig.earnings.replace('₹', '').replace(',', '')
                        # Check if it's a range (e.g., "400 - 600")
                        if '-' in earnings_str:
                            parts = earnings_str.split('-')
                            gig_min = int(parts[0].strip())
                            gig_max = int(parts[1].strip())
                        else:
                            # Single value
                            gig_min = gig_max = int(earnings_str.strip())
                        
                        # Check if gig earnings overlap with filter range
                        if min_earnings is not None and gig_max < min_earnings:
                            continue
                        if max_earnings is not None and gig_min > max_earnings:
                            continue
                        filtered_gigs.append(gig)
                    except (ValueError, IndexError):
                        # If parsing fails, skip this gig
                        continue
                else:
                    # Include gigs with no earnings info
                    filtered_gigs.append(gig)
            gigs = filtered_gigs
        
        # Sorting (after filtering)
        if sort_by == "earnings_asc":
            # Sort by the lower bound of earnings
            gigs.sort(key=lambda x: int(x.earnings.replace('₹', '').replace(',', '').split('-')[0].strip()) if x.earnings and '-' in x.earnings else (int(x.earnings.replace('₹', '').replace(',', '').strip()) if x.earnings else float('inf')))
        elif sort_by == "earnings_desc":
            # Sort by the lower bound of earnings
            gigs.sort(key=lambda x: int(x.earnings.replace('₹', '').replace(',', '').split('-')[0].strip()) if x.earnings and '-' in x.earnings else (int(x.earnings.replace('₹', '').replace(',', '').strip()) if x.earnings else float('-inf')), reverse=True)
        elif sort_by == "time_asc":
            gigs.sort(key=lambda x: x.start_time)
        elif sort_by == "time_desc":
            gigs.sort(key=lambda x: x.start_time, reverse=True)
        elif sort_by == "slots_available":
            gigs.sort(key=lambda x: (x.total_slots - x.booked_slots), reverse=True)
        
        # Apply pagination
        start_idx = skip
        end_idx = skip + limit
        return gigs[start_idx:end_idx]
    
    async def get_unique_locations(self, db: AsyncSession) -> List[str]:
        """Get unique locations from active gigs."""
        query = select(Gig.location).filter(Gig.is_active == True).distinct()
        result = await db.execute(query)
        locations = [loc for loc in result.scalars().all() if loc]  # Filter out None/empty
        return sorted(locations)  # Return sorted list

    async def get_unique_platforms(self, db: AsyncSession) -> List[str]:
        """Get unique platforms from active gigs."""
        query = select(Gig.platform).filter(Gig.is_active == True).distinct()
        result = await db.execute(query)
        platforms = [p for p in result.scalars().all() if p]
        return sorted(platforms, key=lambda x: x.lower())

    async def get_booking_by_user_and_gig(self, db: AsyncSession, user_id: UUID, gig_id: UUID) -> Optional[GigBooking]:
        query = select(GigBooking).filter(GigBooking.user_id == user_id, GigBooking.gig_id == gig_id)
        result = await db.execute(query)
        return result.scalars().first()

    async def book_gig(self, db: AsyncSession, gig_id: UUID, user_id: UUID, slot: Optional[str] = None) -> Optional[GigBooking]:
        # check if gig exists
        gig = await self.get(db, gig_id)
        if not gig:
            return None
        
        # Check availability
        if gig.booked_slots >= gig.total_slots:
            return None # Full
            
        # Create booking
        booking = GigBooking(user_id=user_id, gig_id=gig_id, status="BOOKED", slot=slot)
        db.add(booking)
        
        # Update slot count atomic increment would be better but simple read-modify-write for now
        gig.booked_slots += 1
        db.add(gig)
        
        await db.commit()
        await db.refresh(booking)
        await db.refresh(gig)
        
        # Explicitly set the relationship to avoid lazy load error in async context
        booking.gig = gig
        
        return booking

    async def get_user_bookings(self, db: AsyncSession, user_id: UUID, status: Optional[str] = None) -> List[GigBooking]:
        query = select(GigBooking).options(selectinload(GigBooking.gig)).filter(GigBooking.user_id == user_id)
        if status:
            query = query.filter(GigBooking.status == status)
        result = await db.execute(query)
        return result.scalars().all()


gig = CRUDGig(Gig)
