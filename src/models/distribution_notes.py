from pydantic import BaseModel


class DistributionNotes(BaseModel):
    excellent: int
    good: int
    regular: int
    deficiencies: int
