from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from app.database.database import Base

class Lecture(Base):
    __tablename__ = "Lecture";

    lecture_id = Column(Integer,primary_key=True,index=True)
    lecture_code = Column(String(255),nullable=False,unique=True)
    name = Column(String(255),nullable=False)
    phone = Column(String(20),nullable=False)
    email = Column(String(255),nullable=False)
    department_id = Column(Integer,ForeignKey("departments.id"),nullable= False)
    date_of_birth = Column(DateTime,nullable=True)
    gender = Column(String(10),nullable=False)
    degree = Column(String(255),nullable=False)
    account_id = Column(Integer,ForeignKey("accounts.id"),nullable=False)
