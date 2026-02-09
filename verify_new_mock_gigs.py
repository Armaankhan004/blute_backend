import asyncio
from app.core.database import SessionLocal
from app.models.gig import Gig
from sqlalchemy.future import select

async def verify_new_gigs():
    expected_titles = [
        "Evening Delivery Slot",
        "Morning Rush Hour",
        "Lunch Peak Time",
        "Dinner Peak Time",
        "Airport Rides"
    ]
    
    async with SessionLocal() as session:
        result = await session.execute(select(Gig).where(Gig.title.in_(expected_titles)))
        gigs = result.scalars().all()
        
        found_titles = [gig.title for gig in gigs]
        
        print(f"Found {len(gigs)} out of {len(expected_titles)} expected gigs.")
        
        missing = set(expected_titles) - set(found_titles)
        
        if not missing:
            print("SUCCESS: All new mock gigs found!")
            for gig in gigs:
                 print(f" - {gig.title} ({gig.platform})")
        else:
            print(f"FAILURE: Missing gigs: {missing}")

if __name__ == "__main__":
    asyncio.run(verify_new_gigs())
