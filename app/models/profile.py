from sqlalchemy import Column, String, Date, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.mixins import TimestampMixin

class UserProfile(Base, TimestampMixin):
    __tablename__ = "user_profiles"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    dob = Column(Date, nullable=True)
    address = Column(String, nullable=True)
    locality = Column(String, nullable=True)
    education_qualification = Column(String, nullable=True)
    onboarding_step = Column(String, default="0") # 0=Started, 1=Profile, 2=Docs, 3=Bank, 4=Complete
    
    user = relationship("User", back_populates="profile")
