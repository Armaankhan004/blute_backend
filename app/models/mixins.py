from sqlalchemy import Column, DateTime, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import declarative_mixin

@declarative_mixin
class TimestampMixin:
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

@declarative_mixin
class SoftDeleteMixin:
    is_deleted = Column(Boolean, default=False)
