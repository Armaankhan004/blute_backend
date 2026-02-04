
import asyncio
import uuid
from app.core.database import SessionLocal
from app.crud.gig import gig as gig_crud
from app.models.gig import GigBooking
from sqlalchemy import select

async def main():
    async with SessionLocal() as db:
        try:
            # Gig ID from the user log
            gig_id_str = "c88ba88c-bb3e-48c6-a70e-86dc881c2966"
            gig_id = uuid.UUID(gig_id_str)
            
            # Check Gig Details
            from app.models.gig import Gig
            gig = await gig_crud.get(db, gig_id)
            if gig:
                print(f"Gig Found: {gig.title}")
                print(f" - ID: {gig.id}")
                print(f" - Total Slots: {gig.total_slots}")
                print(f" - Booked Slots: {gig.booked_slots}")
            else:
                print("Gig NOT FOUND!")
            
            # List all bookings for this gig
            query = select(GigBooking).filter(GigBooking.gig_id == gig_id)
            result = await db.execute(query)
            bookings = result.scalars().all()
            
            if not bookings:
                print("No bookings found for this gig.")
            else:
                print(f"Found {len(bookings)} bookings:")
                for b in bookings:
                    print(f" - User: {b.user_id}, Status: {b.status}, Slot: {b.slot}")
            
        except Exception as e:
            print(f"CAUGHT ERROR: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
