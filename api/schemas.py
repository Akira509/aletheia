# Request and Response Models
from pydantic import BaseModel
from typing import Optional, List


class QueryRequest(BaseModel):
    query: str
    mode: str  # fast | research | reflect


class QueryResponse(BaseModel):
    plan: Optional[str] = None
    documents: Optional[List[str]] = None
    analysis: Optional[str] = None
    answer: Optional[str] = None
    final_answer: Optional[str] = None
