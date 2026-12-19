from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean,CheckConstraint
from sqlalchemy.sql import func
from app.database.database import Base

class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer,primary_key=True,index=True)
    password = Column(String(255),nullable=False)
    role = Column(String(100),default="student")
    status = Column(String(10), default="active", nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime, nullable=True)

    __table_args__ = (
        CheckConstraint(
            "role IN ('student', 'teacher', 'university')",
            name="check_user_role"
        ),
    )