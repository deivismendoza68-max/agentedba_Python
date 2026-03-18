from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

from app.domain.contracts import Envelope, SQLColumn, SQLParam, SQLResultPayload
from app.domain.request_model import ReportRequest, FilterItem


def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


DIMENSION_SELECT_MAP = {
    "fecha_dcto": ("CAST(f.[fecha_dcto] AS date)", "fecha"),
    "co": ("dg.[co]", "centro_operacion"),
    "centro_operacion": ("dg.[co]", "centro_operacion"),
    "ciudad": ("dg.[ciudad]", "ciudad"),
    "departamento": ("dg.[departamento]", "departamento"),
    "regional": ("dg.[regional]", "regional"),
    "canal": ("c.[canal]", "canal"),
    "cliente": ("cl.[nombre]", "cliente"),
    "item": ("i.[descripcion_item]", "item"),
    "familia": ("i.[familia]", "familia"),
    "subfamilia": ("i.[subfamilia]", "subfamilia"),
    "marca": ("i.[marca]", "marca"),
    "proveedor": ("i.[proveedor]", "proveedor"),
    "tipo_documento": ("td.[tipo_documento]", "tipo_documento"),
    "documento": ("td.[tipo_documento]", "tipo_documento"),
    "motivo": ("m.[motivo]", "motivo"),
    "uen": ("i.[uen]", "unidad_negocio"),
    "unidad_negocio": ("i.[uen]", "unidad_negocio"),
    "id_uen": ("i.[id_uen]", "id_uen"),
}

FILTER_FIELD_MAP = {
    "co": "dg.[co]",
    "centro_operacion": "dg.[co]",
    "almacen": "dg.[co]",
    "id_co": "dg.[id_co]",
    "ciudad": "dg.[ciudad]",
    "departamento": "dg.[departamento]",
    "regional": "dg.[regional]",
    "cliente": "cl.[nombre]",
    "id_cliente": "cl.[id_cliente]",
    "canal": "c.[canal]",
    "id_canal": "c.[id_canal]",
    "item": "i.[descripcion_item]",
    "familia": "i.[familia]",
    "id_familia": "i.[id_familia]",
    "subfamilia": "i.[subfamilia]",
    "id_subfamilia": "i.[id_subfamilia]",
    "marca": "i.[marca]",
    "id_marca": "i.[id_marca]",
    "proveedor": "i.[proveedor]",
    "id_proveedor": "i.[id_proveedor]",
    "documento": "td.[tipo_documento]",
    "tipo_documento": "td.[tipo_documento]",
    "motivo": "m.[motivo]",
    "uen": "i.[uen]",
    "unidad_negocio": "i.[uen]",
    "id_uen": "i.[id_uen]",
}

SUPPORTED_METRICS = {
    "ventas": ("SUM(f.[vr_vta_sin_iva_pesos])", "ventas", "decimal"),
    "vr_vta_sin_iva_pesos": ("SUM(f.[vr_vta_sin_iva_pesos])", "ventas", "decimal"),
    "costo": ("SUM(f.[costo_vta_pesos])", "costo", "decimal"),
    "costo_vta_pesos": ("SUM(f.[costo_vta_pesos])", "costo", "decimal"),
    "utilidad": ("SUM(f.[vr_utilidad_pesos])", "utilidad", "decimal"),
    "vr_utilidad_pesos": ("SUM(f.[vr_utilidad_pesos])", "utilidad", "decimal"),
    "cantidad": ("SUM(f.[cantidad])", "cantidad", "decimal"),
    "descuentos_pesos": ("SUM(f.[descuentos_pesos])", "descuentos", "decimal"),
    "iva_pesos": ("SUM(f.[iva_pesos])", "iva", "decimal"),
    "precio_vta_sin_iva_pesos": ("SUM(f.[precio_vta_sin_iva_pesos])", "precio", "decimal"),
    "vr_imp_margens": ("SUM(f.[vr_imp_margens])", "imp_margens", "decimal"),
}

DETAIL_METRIC_COLUMN_MAP = {
    "ventas": "f.[vr_vta_sin_iva_pesos]",
    "vr_vta_sin_iva_pesos": "f.[vr_vta_sin_iva_pesos]",
    "costo": "f.[costo_vta_pesos]",
    "costo_vta_pesos": "f.[costo_vta_pesos]",
    "utilidad": "f.[vr_utilidad_pesos]",
    "vr_utilidad_pesos": "f.[vr_utilidad_pesos]",
    "cantidad": "f.[cantidad]",
    "descuentos_pesos": "f.[descuentos_pesos]",
    "iva_pesos": "f.[iva_pesos]",
    "precio_vta_sin_iva_pesos": "f.[precio_vta_sin_iva_pesos]",
    "vr_imp_margens": "f.[vr_imp_margens]",
}

DIMENSION_DEPENDENCIES = {
    "co": {"dg"},
    "centro_operacion": {"dg"},
    "ciudad": {"dg"},
    "departamento": {"dg"},
    "regional": {"dg"},
    "canal": {"c"},
    "cliente": {"cl"},
    "item": {"i"},
    "familia": {"i"},
    "subfamilia": {"i"},
    "marca": {"i"},
    "proveedor": {"i"},
    "tipo_documento": {"td"},
    "documento": {"td"},
    "motivo": {"m"},
    "uen": {"i"},
    "unidad_negocio": {"i"},
    "id_uen": {"i"}
}

FILTER_DEPENDENCIES = {
    "co": {"dg"},
    "centro_operacion": {"dg"},
    "almacen": {"dg"},
    "id_co": {"dg"},
    "ciudad": {"dg"},
    "departamento": {"dg"},
    "regional": {"dg"},
    "cliente": {"cl"},
    "id_cliente": {"cl"},
    "canal": {"c"},
    "id_canal": {"c"},
    "item": {"i"},
    "familia": {"i"},
    "id_familia": {"i"},
    "subfamilia": {"i"},
    "id_subfamilia": {"i"},
    "marca": {"i"},
    "id_marca": {"i"},
    "proveedor": {"i"},
    "id_proveedor": {"i"},
    "documento": {"td"},
    "tipo_documento": {"td"},
    "motivo": {"m"},
}

JOIN_SQL = {
    "dg": "LEFT JOIN [D_Geografia] dg\n    ON f.[sk_geografia] = dg.[sk_geografia]",
    "i": "LEFT JOIN [D_Item] i\n    ON f.[sk_item] = i.[sk_item]",
    "cl": "LEFT JOIN [D_clientes] cl\n    ON f.[sk_cliente] = cl.[sk_cliente]",
    "c": "LEFT JOIN [D_canal] c\n    ON f.[sk_canal] = c.[sk_canal]",
    "mo": "LEFT JOIN [D_moneda] mo\n    ON f.[sk_moneda] = mo.[sk_moneda]",
    "m": "LEFT JOIN [D_motivos] m\n    ON f.[sk_motivo] = m.[sk_motivo]",
    "td": "LEFT JOIN [D_Tipo_documento] td\n    ON f.[sk_tipo_documento] = td.[sk_tipo_documento]",
}


def sql_quote(value: Any) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value).replace("'", "''")
    return f"'{text}'"


def normalize_metric(metric: str | None) -> str:
    if not metric:
        return ""
    return metric.strip().lower()


def deduplicate_filters(filters: List[FilterItem]) -> List[FilterItem]:
    seen = set()
    result: List[FilterItem] = []
    for item in filters:
        key = (item.field.lower(), item.operator.upper(), str(item.value))
        if key not in seen:
            seen.add(key)
            result.append(item)
    return result


def normalize_string_value(value: Any) -> str:
    text = str(value).strip()
    while text.startswith("%"):
        text = text[1:]
    while text.endswith("%"):
        text = text[:-1]
    return text.strip()


def normalize_request_for_basic_sql(request: ReportRequest) -> ReportRequest:
    normalized_filters: List[FilterItem] = []

    for item in request.filters:
        field = item.field.lower()
        operator = item.operator.upper()
        value = item.value

        if field in {"almacen", "centro_operacion", "co"}:
            cleaned = normalize_string_value(value)
            normalized_filters.append(
                FilterItem(field="co", operator="LIKE", value=f"%{cleaned}%")
            )
            continue

        if operator == "LIKE":
            cleaned = normalize_string_value(value)
            value = f"%{cleaned}%" if cleaned else str(item.value)

        normalized_filters.append(
            FilterItem(field=item.field, operator=operator, value=value)
        )

    request.filters = deduplicate_filters(normalized_filters)

    mode = (request.dataset_mode or "").upper()
    metric = normalize_metric(request.metric)
    nl = (request.natural_language_request or "").lower()

    if mode == "DETAIL":
        asks_transactional_detail = any(
            x in nl
            for x in [
                "detalle",
                "detallado",
                "documento",
                "documentos",
                "factura",
                "facturas",
                "transaccion",
                "transacciones",
            ]
        )
        if not asks_transactional_detail and metric in {
            "ventas",
            "vr_vta_sin_iva_pesos",
            "costo",
            "costo_vta_pesos",
            "utilidad",
            "vr_utilidad_pesos",
            "cantidad",
        }:
            request.dataset_mode = "AGGREGATED"

    return request


def build_where_clauses_and_params(
    request: ReportRequest,
) -> Tuple[List[str], List[SQLParam]]:
    clauses: List[str] = []
    params: List[SQLParam] = []

    id_cia = request.id_cia or 1
    clauses.append("dg.[id_cia] = @id_cia")
    params.append(SQLParam(name="@id_cia", type="int", example=str(id_cia)))

    if request.time_range and request.time_range.start and request.time_range.end:
        if request.time_range.start == request.time_range.end:
            clauses.append("f.[fecha_dcto] >= @fecha")
            clauses.append("f.[fecha_dcto] < DATEADD(day, 1, @fecha)")
            params.append(SQLParam(name="@fecha", type="date", example=request.time_range.start))
        else:
            clauses.append("f.[fecha_dcto] >= @start_date")
            clauses.append("f.[fecha_dcto] < DATEADD(day, 1, @end_date)")
            params.append(SQLParam(name="@start_date", type="date", example=request.time_range.start))
            params.append(SQLParam(name="@end_date", type="date", example=request.time_range.end))

    for item in deduplicate_filters(request.filters):
        db_field = FILTER_FIELD_MAP.get(item.field.lower())
        if not db_field:
            continue

        param_base = item.field.lower()
        operator = item.operator.upper()

        if operator == "=":
            pname = f"@{param_base}"
            clauses.append(f"{db_field} = {pname}")
            params.append(SQLParam(name=pname, type="string", example=str(item.value)))

        elif operator == "LIKE":
            pname = f"@{param_base}"
            clauses.append(f"{db_field} LIKE {pname}")
            params.append(SQLParam(name=pname, type="string", example=str(item.value)))

        elif operator == "IN" and isinstance(item.value, list) and item.value:
            in_params = []
            for idx, val in enumerate(item.value, start=1):
                pname = f"@{param_base}_{idx}"
                in_params.append(pname)
                params.append(SQLParam(name=pname, type="string", example=str(val)))
            clauses.append(f"{db_field} IN ({', '.join(in_params)})")

        elif operator == "BETWEEN" and isinstance(item.value, list) and len(item.value) == 2:
            p1 = f"@{param_base}_start"
            p2 = f"@{param_base}_end"
            clauses.append(f"{db_field} BETWEEN {p1} AND {p2}")
            params.append(SQLParam(name=p1, type="string", example=str(item.value[0])))
            params.append(SQLParam(name=p2, type="string", example=str(item.value[1])))

    return clauses, params


def render_inline_sql(sql_template: str, params: List[SQLParam]) -> str:
    rendered = sql_template
    for p in sorted(params, key=lambda x: len(x.name), reverse=True):
        replacement = p.example if p.type in {"int", "decimal"} else sql_quote(p.example)
        rendered = rendered.replace(p.name, replacement)
    return rendered


def get_required_join_aliases(request: ReportRequest) -> List[str]:
    aliases = {"dg"}

    for dim in [d.lower() for d in (request.dimensions or [])]:
        aliases.update(DIMENSION_DEPENDENCIES.get(dim, set()))

    for item in request.filters:
        aliases.update(FILTER_DEPENDENCIES.get(item.field.lower(), set()))

    order = ["dg", "i", "cl", "c", "mo", "m", "td"]
    return [alias for alias in order if alias in aliases]


def build_aggregated_sql(
    request: ReportRequest,
    metric_key: str,
) -> Tuple[str, List[SQLColumn], List[str], List[str]]:
    select_parts: List[str] = []
    order_by_parts: List[str] = []
    columns: List[SQLColumn] = []

    requested_dims = [d.lower() for d in request.dimensions]
    if not requested_dims:
        requested_dims = ["fecha_dcto", "co"]

    for dim in requested_dims:
        if dim in DIMENSION_SELECT_MAP:
            expr, alias = DIMENSION_SELECT_MAP[dim]
            select_parts.append(f"    {expr} AS [{alias}]")
            order_by_parts.append(f"[{alias}]")
            col_type = "date" if alias == "fecha" else "string"
            columns.append(SQLColumn(name=alias, type=col_type))

    if metric_key in {"ventas", "vr_vta_sin_iva_pesos"}:
        select_parts.extend(
            [
                "    SUM(f.[vr_vta_sin_iva_pesos]) AS [ventas]",
                "    SUM(f.[costo_vta_pesos]) AS [costo]",
                "    SUM(f.[vr_utilidad_pesos]) AS [utilidad]",
            ]
        )
        columns.extend(
            [
                SQLColumn(name="ventas", type="decimal"),
                SQLColumn(name="costo", type="decimal"),
                SQLColumn(name="utilidad", type="decimal"),
            ]
        )
        metric_notes = ["Métricas monetarias interpretadas en COP."]
    else:
        metric_expr, metric_alias, metric_type = SUPPORTED_METRICS[metric_key]
        select_parts.append(f"    {metric_expr} AS [{metric_alias}]")
        columns.append(SQLColumn(name=metric_alias, type=metric_type))
        metric_notes = ["La métrica solicitada se devuelve agregada según el grano pedido."]

    join_aliases = get_required_join_aliases(request)
    joins_sql = "\n".join(JOIN_SQL[alias] for alias in join_aliases)

    sql = (
        "SELECT\n"
        + ",\n".join(select_parts)
        + "\nFROM [F_ventas] f\n"
        + joins_sql
    )

    return sql, columns, metric_notes, order_by_parts


def build_detail_sql(request: ReportRequest, metric_key: str) -> Tuple[str, List[SQLColumn]]:
    metric_column = DETAIL_METRIC_COLUMN_MAP[metric_key]
    metric_alias = metric_key if metric_key not in {"ventas", "costo", "utilidad"} else {
        "ventas": "vr_vta_sin_iva_pesos",
        "costo": "costo_vta_pesos",
        "utilidad": "vr_utilidad_pesos",
    }[metric_key]

    join_aliases = get_required_join_aliases(request)
    joins_sql = "\n".join(JOIN_SQL[alias] for alias in join_aliases)

    sql = (
        "SELECT\n"
        "    f.[fecha_dcto],\n"
        "    f.[num_documento],\n"
        "    dg.[co] AS [co],\n"
        f"    {metric_column} AS [{metric_alias}]\n"
        "FROM [F_ventas] f\n"
        + joins_sql
    )

    columns = [
        SQLColumn(name="fecha_dcto", type="date"),
        SQLColumn(name="num_documento", type="int"),
        SQLColumn(name="co", type="string"),
        SQLColumn(name=metric_alias, type="decimal"),
    ]
    return sql, columns


def build_sql_query(request: ReportRequest) -> Dict[str, Any]:
    correlation_id = str(uuid.uuid4())
    request = normalize_request_for_basic_sql(request)
    metric_key = normalize_metric(request.metric)

    if metric_key not in SUPPORTED_METRICS:
        return Envelope(
            type="SERVICE_FAILURE",
            correlation_id=correlation_id,
            timestamp_iso=iso_now(),
            payload={
                "error_code": "UNKNOWN",
                "message": f"Métrica no soportada: {request.metric}",
                "retryable": False,
                "details": {"supported_metrics": sorted(SUPPORTED_METRICS.keys())},
            },
        ).model_dump()

    mode = (request.dataset_mode or "AGGREGATED").upper()

    if mode == "DETAIL":
        base_sql, columns = build_detail_sql(request, metric_key)
        grain: List[str] = []
        metric_notes: List[str] = []
        order_by_clause = "\nORDER BY f.[fecha_dcto], dg.[co], f.[num_documento]"
    else:
        base_sql, columns, metric_notes, order_fields = build_aggregated_sql(request, metric_key)
        requested_dims = [d.lower() for d in request.dimensions] if request.dimensions else ["fecha_dcto", "co"]
        grain = requested_dims
        if not order_fields:
            order_fields = ["[fecha]", "[centro_operacion]"]
        order_by_clause = "\nORDER BY " + ", ".join(order_fields)

    where_clauses, params = build_where_clauses_and_params(request)

    sql = base_sql
    if where_clauses:
        sql += "\nWHERE\n    " + "\n    AND ".join(where_clauses)

    if mode == "AGGREGATED":
        group_by_exprs = []
        dims = [d.lower() for d in request.dimensions] if request.dimensions else ["fecha_dcto", "co"]
        for dim in dims:
            if dim in DIMENSION_SELECT_MAP:
                expr, _ = DIMENSION_SELECT_MAP[dim]
                group_by_exprs.append(expr)
        if group_by_exprs:
            sql += "\nGROUP BY\n    " + ",\n    ".join(group_by_exprs)

    sql += order_by_clause + ";"
    sql_inline = render_inline_sql(sql, params)

    notes = [
        "Consulta de solo lectura (SELECT).",
        "Se aplica filtro de compañía desde D_Geografia (id_cia = 1 por defecto).",
        "Filtro temporal usando rango semiabierto: >= fecha y < DATEADD(day,1,fecha).",
        "Centro de operación se filtra con LIKE sobre D_Geografia.co para compatibilidad con valores parciales.",
        "Se devuelve SQL con valores embebidos en lugar de parámetros @.",
        "Si el SQL aparece con \\n en consola, eso viene de imprimir el JSON serializado; el campo payload.sql ya contiene el texto correcto.",
    ] + metric_notes

    payload = SQLResultPayload(
        mode=mode,
        grain=grain,
        params=params,
        columns=columns,
        sql=sql_inline,
        notes=notes,
    )

    return Envelope(
        type="SQL_RESULT",
        correlation_id=correlation_id,
        timestamp_iso=iso_now(),
        payload=payload.model_dump(),
    ).model_dump()