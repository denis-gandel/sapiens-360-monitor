from pydantic import BaseModel, Field


class Subject(BaseModel):
    name: str = Field(..., description="Nombre de la materia")
    final_grade: float = Field(..., ge=0, le=100, description="Nota final (0-100)")
    teacher_feedback: str = Field(..., description="Comentarios del docente")
