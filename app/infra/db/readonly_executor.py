from __future__ import annotations

from typing import Any, Dict, List

from app.domain.errors import ReadOnlyViolation
from app.infra.db.connection import get_connection


FORBIDDEN_TOKENS = [
    "INSERT ",
    "UPDATE ",
    "DELETE ",
    "MERGE ",
    "DROP ",
    "ALTER ",
    "TRUNCATE ",
    "CREATE ",
    "EXEC ",
    "EXECUTE ",
]


def assert_read_only(sql: str) -> None:
    normalized = " " + sql.upper().strip()
    if not normalized.strip().startswith("SELECT"):
        raise ReadOnlyViolation("Solo se permiten consultas SELECT.")
    for token in FORBIDDEN_TOKENS:
        if token in normalized:
            raise ReadOnlyViolation(f"Token no permitido detectado: {token.strip()}")


def execute_select(sql: str, params: List[Any] | None = None) -> List[Dict[str, Any]]:
    assert_read_only(sql)

    params = params or []
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()

    result: List[Dict[str, Any]] = []
    for row in rows:
        result.append({columns[i]: row[i] for i in range(len(columns))})
    return result