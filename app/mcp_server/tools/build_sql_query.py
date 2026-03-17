from __future__ import annotations

import uuid
from typing import Any, Dict, List, Tuple

from app.domain.contracts import Envelope, SQLColumn, SQLParam, SQLResultPayload
from app.domain.request_model import FilterItem, ReportRequest
from app.mcp_server.resources.kpis_catalog import get_kpis_catalog


DIMENSION_SELECT_MAP = {
    "ciudad": ("dg.[ciudad]", "ciudad"),
    "zona": ("dg.[zona]", "zona"),
    "almacen": ("dg.[almacen]", "almacen"),
    "cliente": ("dc.[cliente]", "cliente"),
    "canal": ("dcan.[canal]", "canal"),
    "item": ("di.[item]", "item"),
    "familia": ("di.[familia]", "familia"),
    "subfamilia": ("di.[subfamilia]", "subfamilia"),
    "marca": ("di.[marca]", "marca"),
    "proveedor": ("di.[proveedor]", "proveedor"),
    "documento": ("dtd.[tipo_documento]", "documento"),
}

FILTER_FIELD_MAP = {
    "ciudad": "dg.[ciudad]",
    "zona": "dg.[zona]",
    "almacen": "dg.[almacen]",
    "cliente": "dc.[cliente]",
    "canal": "dcan.[canal]",
    "item": "di.[item]",
    "familia": "di.[familia]",
    "subfamilia": "di.[subfamilia]",
    "marca": "di.[marca]",
    "proveedor": "di.[proveedor]",
    "documento": "dtd.[tipo_documento]",
}

ID_FILTER_FIELD_MAP = {
    "id_familia": "di.[id_familia]",
    "id_subfamilia": "di.[id_subfamilia]",
    "id_marca": "di.[id_marca]",
    "id_proveedor": "di.[id_proveedor]",
    "id_cliente": "dc.[id_cliente]",
    "id_canal": "dcan.[id_canal]",
    "id_ciudad": "dg.[id_ciudad]",
    "id_zona": "dg.[id_zona]",
    "id_almacen": "dg.[id_almacen]",
}


def build_where_clauses(request: ReportRequest) -> Tuple[List[str], List[Any]]:
    clauses: List[str] = []
    params: List[Any] = []

    clauses.append("dg.[id_cia] = ?")
    params.append(request.id_cia or 1)

    if request.time_range and request.time_range.start and request.time_range.end:
        clauses.append("f.[fecha_dcto] >= ?")
        clauses.append("f.[fecha_dcto] < DATEADD(day, 1, ?)")
        params.append(request.time_range.start)
        params.append(request.time_range.end)

    for item in request.filters:
        if item.field in FILTER_FIELD_MAP:
            db_field = FILTER_FIELD_MAP[item.field]
        elif item.field in ID_FILTER_FIELD_MAP:
            db_field = ID_FILTER_FIELD_MAP[item.field]
        else:
            continue

        if item.operator == "=":
            clauses.append(f"{db_field} = ?")
            params.append(item.value)
        elif item.operator == "LIKE":
            clauses.append(f"{db_field} LIKE ?")
            params.append(item.value)
        elif item.operator == "IN" and isinstance(item.value, list) and item.value:
            placeholders = ", ".join(["?"] * len(item.value))
            clauses.append(f"{db_field} IN ({placeholders})")
            params.extend(item.value)
        elif item.operator == "BETWEEN" and isinstance(item.value, list) and len(item.value) == 2:
            clauses.append(f"{db_field} BETWEEN ? AND ?")
            params.extend(item.value)

    return clauses, params


def build_sql_query(request: ReportRequest) -> Dict[str, Any]:
    correlation_id = str(uuid.uuid4())
    kpis = get_kpis_catalog()

    metric_key = (request.metric or "").lower()
    if metric_key not in kpis:
        return Envelope(
            type="SERVICE_FAILURE",
            correlation_id=correlation_id,
            payload={
                "code": "UNSUPPORTED_METRIC",
                "message": f"Métrica no soportada: {request.metric}",
            },
        ).model_dump()

    metric = kpis[metric_key]
    select_parts: List[str] = []
    group_by_parts: List[str] = []
    columns: List[SQLColumn] = []

    for dim in request.dimensions:
        if dim.lower() in DIMENSION_SELECT_MAP:
            expr, alias = DIMENSION_SELECT_MAP[dim.lower()]
            select_parts.append(f"{expr} AS [{alias}]")
            group_by_parts.append(expr)
            columns.append(SQLColumn(name=alias, type="string"))

    select_parts.append(f"{metric['expression']} AS [{metric_key}]")
    columns.append(SQLColumn(name=metric_key, type=metric["type"]))

    where_clauses, params = build_where_clauses(request)

    sql = f"""
SELECT
    {", ".join(select_parts)}
FROM [F_ventas] f
LEFT JOIN [D_Geografia] dg
    ON f.[sk_geografia] = dg.[sk_geografia]
LEFT JOIN [D_Item] di
    ON f.[sk_item] = di.[sk_item]
LEFT JOIN [D_clientes] dc
    ON f.[sk_cliente] = dc.[sk_cliente]
LEFT JOIN [D_canal] dcan
    ON f.[sk_canal] = dcan.[sk_canal]
LEFT JOIN [D_moneda] dm
    ON f.[sk_moneda] = dm.[sk_moneda]
LEFT JOIN [D_motivos] dmot
    ON f.[sk_motivo] = dmot.[sk_motivo]
LEFT JOIN [D_Tipo_documento] dtd
    ON f.[sk_tipo_documento] = dtd.[sk_tipo_documento]
WHERE
    {" AND ".join(where_clauses)}
"""

    mode = request.dataset_mode
    grain = [d.lower() for d in request.dimensions]

    if mode == "AGGREGATED" and group_by_parts:
        sql += f"\nGROUP BY {', '.join(group_by_parts)}"

    sql += ";"

    result_payload = SQLResultPayload(
        mode=mode,
        grain=grain,
        params=[
            SQLParam(name=f"@p{i+1}", type="string", example=str(p))
            for i, p in enumerate(params)
        ],
        columns=columns,
        sql=sql.strip(),
        notes=[
            "Solo lectura: únicamente SELECT.",
            "Filtro de compañía aplicado desde D_Geografia.id_cia.",
            "Filtro temporal aplicado sobre F_ventas.fecha_dcto.",
            "Joins hechos por surrogate keys sk_*.",
            "Moneda base asumida COP, sin conversión externa.",
        ],
    )

    return Envelope(
        type="SQL_RESULT",
        correlation_id=correlation_id,
        payload=result_payload.model_dump(),
    ).model_dump()