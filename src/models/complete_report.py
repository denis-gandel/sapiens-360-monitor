from typing import List, Dict, Union
from pydantic import BaseModel
from .general_report import GeneralReport
from .analysis_subject import AnalysisSubject
from .recommended_actions import RecommendedActions


class CompleteReport(BaseModel):
    metadata: Dict[str, str]
    general_report: GeneralReport
    subject_analysis: List[AnalysisSubject]
    recommended_actions: RecommendedActions
    alerts: List[Dict[str, Union[str, int, List[str]]]]
    tracking_metrics: Dict[str, Union[float, int]]
