import random
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.otp import OtpRecord
from app.schemas.auth import OtpRequest, OtpVerifyRequest
from fastapi import HTTPException

class OtpService:
    async def create_otp(self, db: AsyncSession, phone_number: str) -> str:
        # Generate 6-digit OTP
        otp_code = f"{random.randint(100000, 999999)}"
        
        # Check for existing active OTPs? (Optional: invalidate old ones)
        
        # Save to DB
        expires_at = datetime.utcnow() + timedelta(minutes=10)
        otp_record = OtpRecord(
            phone_number=phone_number,
            otp_code=otp_code,
            expires_at=expires_at,
            is_used=0,
            attempt_count=0
        )
        db.add(otp_record)
        await db.commit()
        
        # Is this a mock? Yes. Print to console.
        print(f"========================================")
        print(f"OTP for {phone_number}: {otp_code}")
        print(f"========================================")
        
        return otp_code

    async def verify_otp(self, db: AsyncSession, phone_number: str, otp: str) -> bool:
        # Find latest valid OTP
        stmt = select(OtpRecord).where(
            OtpRecord.phone_number == phone_number,
            OtpRecord.is_used == 0,
            OtpRecord.expires_at > datetime.utcnow()
        ).order_by(OtpRecord.created_at.desc())
        
        result = await db.execute(stmt)
        record = result.scalars().first()
        
        if not record:
            return False
            
        if record.otp_code != otp:
            # Increment attempt count?
            record.attempt_count += 1
            await db.commit()
            return False
            
        # Success
        record.is_used = 1
        await db.commit()
        return True

otp_service = OtpService()
