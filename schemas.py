from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class StudentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["Jane Doe"])
    email: EmailStr = Field(..., examples=["jane.doe@university.edu"])
    major: Optional[str] = Field(default=None, max_length=100, examples=["Computer Science"])
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0, examples=[3.85])


class StudentCreate(StudentBase):
    pass


class StudentUpdate(StudentBase):
    """Full replacement schema: name and email required; major and gpa optional."""
    pass


class StudentPatch(BaseModel):
    """Partial update schema: all fields optional."""
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    major: Optional[str] = Field(default=None, max_length=100)
    gpa: Optional[float] = Field(default=None, ge=0.0, le=4.0)


class StudentResponse(StudentBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
