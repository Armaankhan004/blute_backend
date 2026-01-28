from sqlalchemy import Column, String, Boolean
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base
from app.models.mixins import TimestampMixin, SoftDeleteMixin
from sqlalchemy.orm import relationship

class User(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=True)
    phone_number = Column(String, unique=True, index=True, nullable=True)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # Relationships
    profile = relationship("UserProfile", back_populates="user", uselist=False)
    auth_credential = relationship("AuthCredential", back_populates="user", uselist=False)
    bank_details = relationship("BankDetails", back_populates="user", uselist=False)
    subscriptions = relationship("Subscription", back_populates="user")
    files = relationship("FileUpload", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
    bookings = relationship("GigBooking", back_populates="user")
