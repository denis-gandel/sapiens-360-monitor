from typing import List, Dict, Union
from pydantic import BaseModel

class RecommendedActions(BaseModel):
    immediate: List[Dict[str, Union[str, int]]]  # action, priority, estimated_time
    short_term: List[Dict[str, Union[str, int]]]  # 1-4 weeks
    medium_term: List[Dict[str, Union[str, int]]]  # 1-3 months
