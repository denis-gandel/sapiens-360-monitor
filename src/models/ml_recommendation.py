from pydantic import BaseModel, Field
from typing import List


class MLRecommendation(BaseModel):
    """Recomendación generada por el modelo de Machine Learning"""
    
    recommendation_type: str = Field(
        ...,
        description="Tipo de recomendación: estudio, tutoria, recursos, habitos, etc."
    )
    description: str = Field(
        ...,
        description="Descripción detallada de la recomendación"
    )
    priority: int = Field(
        ...,
        ge=1,
        le=5,
        description="Prioridad de la recomendación (1=baja, 5=crítica)"
    )
    expected_impact: str = Field(
        ...,
        description="Impacto esperado: bajo, medio, alto"
    )
    target_subjects: List[str] = Field(
        default_factory=list,
        description="Materias específicas a las que aplica"
    )
    estimated_improvement: float = Field(
        ...,
        description="Mejora estimada en puntos de promedio"
    )
    timeframe_weeks: int = Field(
        ...,
        description="Tiempo estimado para ver resultados (en semanas)"
    )
    action_items: List[str] = Field(
        default_factory=list,
        description="Pasos específicos a seguir"
    )
