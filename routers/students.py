from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from database import get_db
from models import Student
from schemas import StudentCreate, StudentPatch, StudentResponse, StudentUpdate

router = APIRouter(prefix="/students", tags=["Students"])


# 1. CREATE — POST /students
@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    existing = db.query(Student).filter(Student.email == student.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A student with email '{student.email}' already exists.",
        )

    db_student = Student(**student.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


# 2. READ ALL — GET /students (with optional major & min_gpa filters)
@router.get("/", response_model=List[StudentResponse])
def get_students(
    major: Optional[str] = Query(default=None, description="Filter by exact major"),
    min_gpa: Optional[float] = Query(default=None, ge=0.0, le=4.0, description="Filter by minimum GPA"),
    db: Session = Depends(get_db),
):
    query = db.query(Student)

    if major is not None:
        query = query.filter(Student.major == major)
    if min_gpa is not None:
        query = query.filter(Student.gpa >= min_gpa)

    return query.all()


# 3. READ ONE — GET /students/{id}
@router.get("/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id {student_id} not found.",
        )
    return student


# 4. FULL UPDATE — PUT /students/{id}
@router.put("/{student_id}", response_model=StudentResponse)
def replace_student(student_id: int, student_data: StudentUpdate, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id {student_id} not found.",
        )

    # Check if the updated email belongs to a different student
    if student_data.email != student.email:
        email_taken = db.query(Student).filter(Student.email == student_data.email).first()
        if email_taken:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Email '{student_data.email}' is already in use by another student.",
            )

    # Full replacement: overwrite all fields (including resetting optional fields to None if omitted)
    for field, value in student_data.model_dump().items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)
    return student


# 5. PARTIAL UPDATE — PATCH /students/{id}
@router.patch("/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, student_data: StudentPatch, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id {student_id} not found.",
        )

    update_fields = student_data.model_dump(exclude_unset=True)

    # Check email uniqueness only if email is included in the PATCH payload
    if "email" in update_fields and update_fields["email"] != student.email:
        email_taken = db.query(Student).filter(Student.email == update_fields["email"]).first()
        if email_taken:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Email '{update_fields['email']}' is already in use by another student.",
            )

    for field, value in update_fields.items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)
    return student


# 6. DELETE — DELETE /students/{id}
@router.delete("/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id {student_id} not found.",
        )

    db.delete(student)
    db.commit()
    return {"message": f"Student with id {student_id} deleted successfully."}