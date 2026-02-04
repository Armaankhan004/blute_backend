import asyncio
from app.core.database import SessionLocal
from app.models.gig import Gig
from sqlalchemy.future import select

async def verify_gig():
    async with SessionLocal() as session:
        result = await session.execute(select(Gig).where(Gig.title == 'Mock Evening Delivery'))
        gig = result.scalars().first()
        if gig:
            print("SUCCESS: Mock gig found!")
            print(f"Gig ID: {gig.id}")
            print(f"Title: {gig.title}")
        else:
            print("FAILURE: Mock gig NOT found.")

if __name__ == "__main__":
    asyncio.run(verify_gig())
