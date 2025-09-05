from pydantic import BaseModel
from typing import List


class SubjectStatistics(BaseModel):
    achievement_percentage: float
    domain_level: str
    strong_points: List[str]
    areas_for_improvement: List[str]
