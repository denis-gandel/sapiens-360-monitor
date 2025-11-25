from typing import List, Dict, Union
from pydantic import BaseModel

class RecommendedActions(BaseModel):
    immediate: List[Dict[str, Union[str, int]]]
    short_term: List[Dict[str, Union[str, int]]]
    medium_term: List[Dict[str, Union[str, int]]]
