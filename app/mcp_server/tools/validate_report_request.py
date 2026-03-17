from __future__ import annotations

import uuid
from typing import Any, Dict, List

from app.domain.contracts import Envelope
from app.domain.request_model import ReportRequest
from app.infra.config import settings
from app.mcp_server.resources.kpis_catalog import get_kpis_catalog



SUPPORTED_DIMENSIONS = {
    "ciudad": "dg.ciudad",
    "zona": "dg.zona",
    "almacen": "dg.almacen",
    "cliente": "dc.cliente",
    "canal": "dcan.canal",
    "item": "di.item",
    "familia": "di.familia",
    "subfamilia": "di.subfamilia",
    "marca": "di.marca",
    "proveedor": "di.proveedor",
    "documento": "dtd.tipo_documento",
}


def validate_report_request(request: ReportRequest) -> Dict[str, Any]:
    correlation_id = str(uuid.uuid4())
    missing_params: List[Dict[str, str]] = []

    kpis = get_kpis_catalog()

    metric = request.metric
    if not metric:
        missing_params.append({
            "field": "metric",
            "reason": "No se identificó la métrica solicitada."
        })
    elif metric.lower() not in kpis:
        missing_params.append({
            "field": "metric",
            "reason": f"Métrica no soportada: {metric}"
        })

    if not request.time_range or not request.time_range.start or not request.time_range.end:
        missing_params.append({
            "field": "time_range",
            "reason": "Debes indicar un rango de fechas completo."
        })

    unsupported_dims = [d for d in request.dimensions if d.lower() not in SUPPORTED_DIMENSIONS]
    if unsupported_dims:
        missing_params.append({
            "field": "dimensions",
            "reason": f"Dimensiones no soportadas: {', '.join(unsupported_dims)}"
        })

    if missing_params:
        envelope = Envelope(
            type="MISSING_PARAMS",
            correlation_id=correlation_id,
            payload={
                "missing_params": missing_params,
                "guidance": (
                    "Proporciona la métrica, rango de fechas y dimensiones válidas. "
                    "Si no indicas compañía, se asumirá id_cia=1."
                ),
            },
        )
        return envelope.model_dump()

    normalized = request.model_copy(deep=True)
    if normalized.id_cia is None:
        normalized.id_cia = settings.default_id_cia

    envelope = Envelope(
        type="VALID_REPORT_REQUEST",
        correlation_id=correlation_id,
        payload={"request": normalized.model_dump()},
    )
    return envelope.model_dump()