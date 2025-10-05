from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

class MemoryObject(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    content_summary: str
    characters: List[str] = []
    setting: Optional[str] = None
    key_events: List[str] = []
    themes: List[str] = []
    importance_score: float = 0.5
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    access_count: int = 0
    embedding: List[float] = []
    extra: Dict[str, Any] = {}