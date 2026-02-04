import asyncio
import uuid
from datetime import datetime, timedelta
from app.core.database import SessionLocal
from app.models.gig import Gig
from sqlalchemy.future import select

async def seed_gigs():
    async with SessionLocal() as session:
        print("Checking existing gigs...")
        result = await session.execute(select(Gig))
        existing_gigs = result.scalars().all()
        
        if existing_gigs:
            print(f"Found {len(existing_gigs)} existing gigs. Skipping seed.")
            return

        print("Seeding gigs...")
        
        now = datetime.utcnow()
        
        gigs_data = [
            # High Demand (Filling Fast) - > 80%
            {
                "platform": "blinkit",
                "title": "Evening Delivery Slot",
                "description": "Deliver groceries in high demand area.",
                "earnings": "₹500 - ₹800",
                "location": "Indiranagar, Bangalore",
                "start_time": now + timedelta(days=1, hours=10),
                "end_time": now + timedelta(days=1, hours=14),
                "total_slots": 50,
                "booked_slots": 42, # 84%
                "requirements": {"vehicle": "bike", "license": True},
            },
            # High Demand (Almost Full) - > 70%
            {
                "platform": "zepto",
                "title": "Morning Rush Hour",
                "description": "10-minute grocery delivery.",
                "earnings": "₹400 - ₹600",
                "location": "Koramangala, Bangalore",
                "start_time": now + timedelta(days=2, hours=6),
                "end_time": now + timedelta(days=2, hours=10),
                "total_slots": 100,
                "booked_slots": 75, # 75%
                "requirements": {"vehicle": "scooter", "smartphone": True},
            },
            # Moderate Demand - < 70%
            {
                "platform": "swiggy",
                "title": "Lunch Peak Time",
                "description": "Food delivery during lunch hours.",
                "earnings": "₹300 - ₹500",
                "location": "HSR Layout, Bangalore",
                "start_time": now + timedelta(days=1, hours=12),
                "end_time": now + timedelta(days=1, hours=16),
                "total_slots": 80,
                "booked_slots": 40, # 50%
                "requirements": {"bag": "swiggy_bag"},
            },
             {
                "platform": "zomato",
                "title": "Dinner Peak Time",
                "description": "Food delivery during dinner hours.",
                "earnings": "₹600 - ₹900",
                "location": "Jayanagar, Bangalore",
                "start_time": now + timedelta(days=1, hours=19),
                "end_time": now + timedelta(days=1, hours=23),
                "total_slots": 60,
                "booked_slots": 10, # 16%
                "requirements": {"shirt": "zomato_red"},
            },
             {
                "platform": "uber",
                "title": "Airport Rides",
                "description": "Rides to and from airport",
                "earnings": "₹1200 - ₹2000",
                "location": "KIA, Bangalore",
                "start_time": now + timedelta(days=3, hours=4),
                "end_time": now + timedelta(days=3, hours=10),
                "total_slots": 20,
                "booked_slots": 18, # 90% (Should appear in Top Demands)
                "requirements": {"car": "sedan"},
            },
        ]

        for gig_data in gigs_data:
            gig = Gig(**gig_data)
            session.add(gig)
        
        await session.commit()
        print("Seeding complete!")

if __name__ == "__main__":
    asyncio.run(seed_gigs())
