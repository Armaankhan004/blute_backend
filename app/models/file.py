from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.core.database import Base
from app.models.mixins import TimestampMixin

class FileUpload(Base, TimestampMixin):
    __tablename__ = "file_uploads"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    file_type = Column(String, nullable=False) # AADHAR, PAN, CERTS, OTHER
    file_path = Column(String, nullable=False)
    content_type = Column(String, nullable=True)
    
    user = relationship("User", back_populates="files")
