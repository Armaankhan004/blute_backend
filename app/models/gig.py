from sqlalchemy import Column, String, Integer, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from app.core.database import Base
from app.models.mixins import TimestampMixin

class Gig(Base, TimestampMixin):
    __tablename__ = "gigs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    platform = Column(String, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    earnings = Column(String, nullable=True)
    location = Column(String, nullable=True)
    requirements = Column(JSONB, nullable=True)  # Using JSONB for flexibility
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    total_slots = Column(Integer, nullable=False)
    booked_slots = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)

    # Relationships
    bookings = relationship("GigBooking", back_populates="gig")

class GigBooking(Base):
    __tablename__ = "gig_bookings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    gig_id = Column(UUID(as_uuid=True), ForeignKey("gigs.id"), nullable=False)
    slot = Column(String, nullable=True) # Selected time slot (e.g., "5.00 PM")
    status = Column(String, default="BOOKED")  # BOOKED, CANCELLED, COMPLETED
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="bookings")
    gig = relationship("Gig", back_populates="bookings")
