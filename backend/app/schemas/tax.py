from pydantic import BaseModel
from typing import List, Dict


class TaxObligationResponse(BaseModel):
    niu: str
    obligations: List[Dict]
    total_estimated: float