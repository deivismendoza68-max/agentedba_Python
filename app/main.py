from __future__ import annotations

import json
import logging
from typing import Any, Dict

from app.domain.request_model import FilterItem, ReportRequest, TimeRange
from app.infra.logging import setup_logging
from app.mcp_server.tools.build_sql_query import build_sql_query
from app.mcp_server.tools.resolve_dimension_value import resolve_dimension_value
from app.mcp_server.tools.validate_report_request import validate_report_request

logger = logging.getLogger(__name__)


def naive_parse_user_request(user_text: str) -> ReportRequest:
    """
    Parser base de ejemplo.
    En producción, esto debería salir del intake_agent o de un parser más fino.
    """
    lower = user_text.lower()

    metric = None
    if "ventas" in lower:
        metric = "ventas"
    elif "unidades" in lower:
        metric = "unidades"
    elif "documentos" in lower:
        metric = "documentos"

    dimensions = []
    for d in [
        "familia", "subfamilia", "marca", "proveedor",
        "ciudad", "zona", "almacen", "cliente", "canal", "item"
    ]:
        if d in lower:
            dimensions.append(d)

    filters = []
    if "barranquilla" in lower:
        filters.append(FilterItem(field="ciudad", operator="=", value="Barranquilla"))

    time_range = None
    if "enero 2026" in lower:
        time_range = TimeRange(start="2026-01-01", end="2026-01-31")

    return ReportRequest(
        natural_language_request=user_text,
        metric=metric,
        dimensions=dimensions,
        filters=filters,
        time_range=time_range,
        dataset_mode="AGGREGATED",
    )


def run_request(user_text: str) -> Dict[str, Any]:
    request = naive_parse_user_request(user_text)

    validation = validate_report_request(request)
    if validation["type"] != "VALID_REPORT_REQUEST":
        return validation

    normalized_request = ReportRequest(**validation["payload"]["request"])

    resolution_plan = resolve_dimension_value(normalized_request)
    logger.info("Resolution plan: %s", json.dumps(resolution_plan, ensure_ascii=False))

    sql_result = build_sql_query(normalized_request)
    return sql_result


if __name__ == "__main__":
    setup_logging()

    sample = "Muéstrame ventas por familia en Barranquilla para enero 2026"
    result = run_request(sample)
    print(json.dumps(result, indent=2, ensure_ascii=False))

