from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List

app = FastAPI(title="Students API", version="1.0.0")

#Схемы

class StudentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    age: int = Field(ge=16, le=60)
    email: EmailStr
    course: int = Field(ge=1, le=6)

class StudentResponse(BaseModel):
    id: int
    name: str
    age: int
    email: str
    course: int

class StudentUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    age: Optional[int] = Field(default=None, ge=16, le=60)
    email: Optional[EmailStr] = None
    course: Optional[int] = Field(default=None, ge=1, le=6)

#База данных (в памяти)

students_db: dict = {}
counter: int = 0

#Эндпоинты

@app.get("/students", response_model=List[StudentResponse])
def get_all_students(course: Optional[int] = None):
    """Получить список всех студентов. Можно фильтровать по курсу: ?course=2"""
    students = list(students_db.values())
    if course is not None:
        students = [s for s in students if s["course"] == course]
    return students

@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student(student_id: int):
    """Получить одного студента по ID"""
    if student_id not in students_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Студент с id={student_id} не найден"
        )
    return students_db[student_id]

@app.post("/students", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(student: StudentCreate):
    """Создать нового студента"""
    global counter
    counter += 1
    new_student = {"id": counter, **student.dict()}
    students_db[counter] = new_student
    return new_student

@app.put("/students/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, student: StudentCreate):
    """Полностью обновить студента"""
    if student_id not in students_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Студент с id={student_id} не найден"
        )
    updated = {"id": student_id, **student.dict()}
    students_db[student_id] = updated
    return updated

@app.patch("/students/{student_id}", response_model=StudentResponse)
def partial_update_student(student_id: int, student: StudentUpdate):
    """Частично обновить студента"""
    if student_id not in students_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Студент с id={student_id} не найден"
        )
    existing = students_db[student_id]
    update_data = student.dict(exclude_unset=True)
    existing.update(update_data)
    return existing

@app.delete("/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: int):
    """Удалить студента"""
    if student_id not in students_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Студент с id={student_id} не найден"
        )
    del students_db[student_id]