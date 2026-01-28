import asyncio
import sys
import os

# Add parent directory to path so we can import 'app'
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.core.database import SessionLocal
from app.services.otp_service import otp_service
from app.models.otp import OtpRecord
from sqlalchemy.future import select

async def verify_otp_flow():
    print("Testing OTP Service...")
    async with SessionLocal() as db:
        try:
            phone = "9999999999"
            print(f"1. Creating OTP for {phone}")
            otp_code = await otp_service.create_otp(db, phone)
            print(f"   Success! OTP Code: {otp_code}")
            
            print(f"2. Verifying OTP...")
            is_valid = await otp_service.verify_otp(db, phone, otp_code)
            print(f"   Verification Result: {is_valid}")
            
            if is_valid:
                print("OTP Flow Verified Successfully!")
            else:
                print("OTP Verification Failed!")
                
        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(verify_otp_flow())
