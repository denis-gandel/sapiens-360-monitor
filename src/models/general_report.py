from pydantic import BaseModel
from .distribution_notes import DistributionNotes

class GeneralReport(BaseModel):
    overall_average: float
    median: float
    highest_grade: float
    lowest_grade: float
    total_subjects: int
    passed_subjects: int
    failed_subjects: int
    grade_distribution: DistributionNotes
    overall_status: str
    risk_level: str  # "low", "medium", "high"
    trend: str  # "improving", "stable", "worsening"
    pass_percentage: float
