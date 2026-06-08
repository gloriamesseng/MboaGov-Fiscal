from pydantic import BaseModel
from typing import List


class ProcedureGuideResponse(BaseModel):
    title: str
    required_documents: List[str]
    fees: str
    steps: List[str]