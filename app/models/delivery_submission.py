from sqlalchemy import Column, String, Integer, Date, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
import uuid
from app.core.database import Base
from app.models.mixins import TimestampMixin

class DeliverySubmission(Base, TimestampMixin):
    __tablename__ = "delivery_submissions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    partner = Column(String, nullable=False)  # e.g., "Zepto", "Zomato"
    date = Column(Date, nullable=False)  # Date of delivery
    delivery_count = Column(Integer, nullable=False)  # Number of deliveries
    screenshot_paths = Column(ARRAY(String), nullable=False)  # Array of file paths
    coins_earned = Column(Integer, default=1)  # Blute coins earned (1 per delivery)
    
    # Relationships
    user = relationship("User", backref="delivery_submissions")
