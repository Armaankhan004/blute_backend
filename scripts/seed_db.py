import asyncio
import random
from datetime import date, datetime, timedelta
from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.user import User
from app.models.auth import AuthCredential
from app.models.profile import UserProfile
from app.models.bank import BankDetails
from app.models.file import FileUpload
from app.models.otp import OtpRecord
from app.models.subscription import SubscriptionPlan, Subscription
from app.models.notification import Notification

async def seed_data():
    async with SessionLocal() as db:
        print("Seeding database...")
        
        # 1. Create Subscription Plans
        standard_plan = SubscriptionPlan(
            name="Standard Plan",
            price=19.99,
            duration_days=30,
            description="Basic features for 30 days"
        )
        premium_plan = SubscriptionPlan(
            name="Premium Plan",
            price=49.99,
            duration_days=90,
            description="All features for 90 days"
        )
        db.add_all([standard_plan, premium_plan])
        await db.flush()
        
        # 2. Create Users
        users = []
        for i in range(5):
            user = User(
                email=f"user{i+1}@example.com",
                phone_number=f"987654321{i}",
                is_active=True,
                is_verified=True
            )
            users.append(user)
        db.add_all(users)
        await db.flush()
        
        # 3. Create Profiles, Auth, Bank for each user
        for i, user in enumerate(users):
            # Auth
            auth = AuthCredential(
                user_id=user.id,
                password_hash=get_password_hash("password123")
            )
            db.add(auth)
            
            # Profile
            profile = UserProfile(
                user_id=user.id,
                first_name=f"User{i+1}",
                last_name="Test",
                dob=date(1990 + i, 1, 1),
                address=f"{100+i} Test St",
                locality="Test City",
                education_qualification="Bachelor Degree",
                onboarding_step="4" # Completed
            )
            db.add(profile)
            
            # Bank
            bank = BankDetails(
                user_id=user.id,
                account_number=f"1234567890{i}",
                bank_name="Test Bank",
                branch_name="Main Branch",
                ifsc_code="TEST0001234",
                upi_id=f"user{i+1}@upi",
                is_verified=True
            )
            db.add(bank)
            
            # Subscription (for first 2 users)
            if i < 2:
                sub = Subscription(
                    user_id=user.id,
                    plan_id=standard_plan.id,
                    start_date=datetime.now(),
                    end_date=datetime.now() + timedelta(days=30),
                    status="ACTIVE"
                )
                db.add(sub)
            
            # Notifications
            notif = Notification(
                user_id=user.id,
                title="Welcome!",
                body="Welcome to Blute Mobile App.",
                is_read=False
            )
            db.add(notif)
            
        await db.commit()
        print("Database seeded successfully!")

if __name__ == "__main__":
    asyncio.run(seed_data())
