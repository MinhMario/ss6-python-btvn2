from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

class CreateStudent(BaseModel):
    id: int
    code: str
    name: str
    email: str
    age: int

def validate_student(student: CreateStudent):
    if not student.name.strip():
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    if not student.email.strip():
        raise HTTPException(status_code=400, detail="Email cannot be empty")
    if student.age <= 0:
        raise HTTPException(status_code=400, detail="Age must be > 0")

@app.post("/students", status_code=201)
def add_student(student: CreateStudent):
    if any(s['id'] == student.id for s in students):
        raise HTTPException(status_code=409, detail="Duplicate id")
    if any(s['code'] == student.code for s in students):
        raise HTTPException(status_code=409, detail="Duplicate code")
    validate_student(student)
    new_student = {
        "id": student.id,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }
    students.append(new_student)
    return new_student

@app.get("/students")
def show_students(
    keyword: str = None,
    min_age: int = None,
    max_age: int = None
):
    result = students
    if keyword:
        keyword_lower = keyword.lower()
        result = [
            s for s in result
            if keyword_lower in s['name'].lower()
            or keyword_lower in s['code'].lower()
            or keyword_lower in s['email'].lower()
        ]
    if min_age is not None:
        result = [s for s in result if s['age'] >= min_age]
    if max_age is not None:
        result = [s for s in result if s['age'] <= max_age]
    return result

@app.get("/students/{student_id}")
def get_student_by_id(student_id: int):
    for s in students:
        if s['id'] == student_id:
            return s
    raise HTTPException(status_code=404, detail="Student not found")

@app.put("/students/{student_id}")
def update_student(student: CreateStudent, student_id: int):
    target = next((s for s in students if s['id'] == student_id), None)
    if not target:
        raise HTTPException(status_code=404, detail="Student not found")
    if any(s['code'] == student.code and s['id'] != student_id for s in students):
        raise HTTPException(status_code=409, detail="Duplicate code")
    validate_student(student)
    target['code'] = student.code
    target['name'] = student.name
    target['email'] = student.email
    target['age'] = student.age
    return target

@app.delete("/students/{student_id}", status_code=204)
def delete_student(student_id: int):
    found = next((s for s in students if s['id'] == student_id), None)
    if not found:
        raise HTTPException(status_code=404, detail="Student not found")
    students.remove(found)