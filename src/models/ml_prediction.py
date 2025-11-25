from pydantic import BaseModel, Field
from typing import List, Dict


class MLPrediction(BaseModel):
    """Predicción del modelo de Machine Learning sobre el riesgo académico"""
    
    risk_probability: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Probabilidad de pérdida del año (0.0 - 1.0)"
    )
    risk_level: str = Field(
        ...,
        description="Nivel de riesgo: bajo, medio, alto, critico"
    )
    confidence_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confianza del modelo en la predicción"
    )
    key_risk_factors: List[str] = Field(
        default_factory=list,
        description="Principales factores que contribuyen al riesgo"
    )
    feature_importance: Dict[str, float] = Field(
        default_factory=dict,
        description="Importancia de cada característica en la predicción"
    )
    predicted_final_average: float = Field(
        ...,
        description="Promedio final estimado si continúa la tendencia actual"
    )
