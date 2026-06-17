from pydantic import BaseModel
from typing import List, Any, Optional

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    query: str
    vendors_found: int
    results: List[Any]
    summary: str
