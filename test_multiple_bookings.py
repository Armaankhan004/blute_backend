
import asyncio
import uuid
from app.core.database import SessionLocal
from app.crud.gig import gig as gig_crud
from app.models.user import User
from sqlalchemy import select

async def main():
    async with SessionLocal() as db:
        try:
            # 1. Get a user
            result = await db.execute(select(User).limit(1))
            user = result.scalars().first()
            if not user:
                print("No user found")
                return
            
            gig_id = uuid.UUID("c88ba88c-bb3e-48c6-a70e-86dc881c2966") # Evening Delivery Slot
            
            print(f"User: {user.id}")
            print(f"Gig: {gig_id}")
            
            # 2. Book Slot A
            slot_a = "5.00 PM"
            print(f"Attempting to book Slot A: {slot_a}")
            
            # We need to simulate the API check manually because valid CRUD allows dupes if not checked
            # The API does: existing_booking = await gig_crud.get_booking_by_user_and_gig(...)
            existing = await gig_crud.get_booking_by_user_and_gig(db, user.id, gig_id)
            if existing:
                print("API Check: Booking already exists for this gig (Logic prevents duplicates)")
            else:
                b1 = await gig_crud.book_gig(db, gig_id, user.id, slot=slot_a)
                print(f"Booked Slot A: {b1.slot}")
            
            # 3. Book Slot B
            slot_b = "6.30 PM"
            print(f"Attempting to book Slot B: {slot_b}")
            
            # API Check again
            existing = await gig_crud.get_booking_by_user_and_gig(db, user.id, gig_id)
            if existing:
                print(f"API Check FAILED: Gig is already booked (ID: {existing.id}, Slot: {existing.slot})")
                print("This confirms the user restriction.")
            else:
                b2 = await gig_crud.book_gig(db, gig_id, user.id, slot=slot_b)
                print(f"Booked Slot B: {b2.slot}")
            
        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
