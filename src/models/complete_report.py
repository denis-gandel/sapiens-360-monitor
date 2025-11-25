from typing import List, Dict, Union, Optional
from pydantic import BaseModel
from .general_report import GeneralReport
from .analysis_subject import AnalysisSubject
from .recommended_actions import RecommendedActions
from .ml_prediction import MLPrediction
from .ml_recommendation import MLRecommendation


class CompleteReport(BaseModel):
    metadata: Dict[str, str]
    general_report: GeneralReport
    subject_analysis: List[AnalysisSubject]
    recommended_actions: RecommendedActions
    alerts: List[Dict[str, Union[str, int, List[str]]]]
    tracking_metrics: Dict[str, Union[float, int]]
    ml_prediction: Optional[MLPrediction] = None
    ml_recommendations: List[MLRecommendation] = []
