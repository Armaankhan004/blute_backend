from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=False)

SessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

Base = declarative_base()

# Import all models to ensure they are registered
from app.models.user import User
from app.models.auth import AuthCredential
from app.models.profile import UserProfile
from app.models.bank import BankDetails
from app.models.file import FileUpload
from app.models.subscription import Subscription, SubscriptionPlan
from app.models.notification import Notification
from app.models.otp import OtpRecord
from app.models.gig import Gig, GigBooking
from app.models.delivery_submission import DeliverySubmission

async def get_db():
    async with SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
