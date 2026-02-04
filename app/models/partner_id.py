from sqlalchemy import Column, String, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from app.core.database import Base
from app.models.mixins import TimestampMixin
from sqlalchemy.orm import relationship

class PartnerID(Base, TimestampMixin):
    __tablename__ = "partner_ids"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    platform = Column(String, nullable=False) # e.g., 'Zepto', 'Swiggy'
    partner_id_code = Column(String, nullable=False)
    id_photo_url = Column(String, nullable=True) # URL to stored image
    
    # Relationships
    user = relationship("User", back_populates="partner_ids")
