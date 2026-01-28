from sqlalchemy import Column, String, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.mixins import TimestampMixin

class BankDetails(Base, TimestampMixin):
    __tablename__ = "bank_details"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    account_number = Column(String, nullable=True)
    bank_name = Column(String, nullable=True)
    branch_name = Column(String, nullable=True)
    ifsc_code = Column(String, nullable=True)
    upi_id = Column(String, nullable=True)
    is_verified = Column(Boolean, default=False)
    
    user = relationship("User", back_populates="bank_details")
