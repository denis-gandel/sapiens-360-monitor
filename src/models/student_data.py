from pydantic import BaseModel, Field, validator
from .academic_grade import AcademicGrade
from .subject import Subject
from typing import List


class StudentData(BaseModel):
    subjects: List[Subject] = Field(
        ..., description="Lista de materias con notas y feedback"
    )
    academic_grade: AcademicGrade = Field(..., description="Nivel educativo")
    specific_level: str = Field(
        ..., description="Nivel específico (ej: Primero de primaria)"
    )

    @validator("subjects")
    def validate_subjects(cls, v):
        if len(v) == 0:
            raise ValueError("Debe proporcionar al menos una materia")
        return v
