from pydantic import BaseModel
from .subject_statistics import SubjectStatistics
from typing import List, Union, Dict


class AnalysisSubject(BaseModel):
    name: str
    grade: float
    status: str
    performance_category: str
    statistics: SubjectStatistics
    feedback_processed: Dict[str, Union[str, List[str]]]
    recommendations: List[Dict[str, Union[str, int]]]
    resources: List[Dict[str, str]]
    requires_attention: bool
    improvement_priority: int  # 1-5, donde 5 es máxima prioridad
