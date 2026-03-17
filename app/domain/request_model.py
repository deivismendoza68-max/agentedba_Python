from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class TimeRange(BaseModel):
    start: Optional[str] = None
    end: Optional[str] = None


class FilterItem(BaseModel):
    field: str
    operator: Literal["=", "IN", "LIKE", "BETWEEN"] = "="
    value: Any


class ReportRequest(BaseModel):
    natural_language_request: str = Field(..., description="Pregunta original del usuario")
    metric: Optional[str] = None
    dimensions: List[str] = Field(default_factory=list)
    filters: List[FilterItem] = Field(default_factory=list)
    time_range: Optional[TimeRange] = None
    dataset_mode: Literal["DETAIL", "AGGREGATED"] = "AGGREGATED"
    id_cia: Optional[int] = None
    extra_context: Dict[str, Any] = Field(default_factory=dict)