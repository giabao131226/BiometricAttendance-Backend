
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, CheckConstraint, ForeignKey
from sqlalchemy.sql import func
from app.database.database import Base

class Administrative(Base):
    __tablename__ = "administrative"
    id = Column(Integer, primary_key=True, index=True)
    class_code = Column(String(20), unique=True, nullable=False)
    class_name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    lecturer_id = Column(Integer, nullable=True)
    major_id = Column(Integer, ForeignKey("major.id"), nullable=False)
    status = Column(String(10), default="active", nullable=False)
    created_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'inactive')",
            name="check_administrative_status",
        ),
    )