from sqlalchemy import Column, Float, Integer, String
from database import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    major = Column(String, nullable=True)
    gpa = Column(Float, nullable=True)
    