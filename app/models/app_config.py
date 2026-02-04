from sqlalchemy import Column, String, Integer, Boolean, Float
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.core.database import Base
from app.models.mixins import TimestampMixin

class AppConfig(Base, TimestampMixin):
    __tablename__ = "app_config"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    key = Column(String, unique=True, nullable=False, index=True)  # Setting key
    value = Column(String, nullable=False)  # Setting value (stored as string)
    description = Column(String, nullable=True)  # Human-readable description
    value_type = Column(String, nullable=False, default='string')  # 'string', 'integer', 'boolean', 'float'
    is_active = Column(Boolean, default=True)  # Allow disabling config without deleting
