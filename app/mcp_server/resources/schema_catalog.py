from __future__ import annotations

from typing import Any, Dict
from app.mcp_server.loader import load_schema


def get_schema_catalog() -> Dict[str, Any]:
    return load_schema()