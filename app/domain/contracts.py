from __future__ import annotations

from typing import Any, Dict, List
from pydantic import BaseModel


class Envelope(BaseModel):
    type: str
    correlation_id: str
    payload: Dict[str, Any]


class SQLColumn(BaseModel):
    name: str
    type: str


class SQLParam(BaseModel):
    name: str
    type: str
    example: str


class SQLResultPayload(BaseModel):
    mode: str
    grain: List[str]
    params: List[SQLParam]
    columns: List[SQLColumn]
    sql: str
    notes: List[str]