from __future__ import annotations

import re
from datetime import date, timedelta
from typing import List, Optional

from app.domain.request_model import FilterItem, ReportRequest, TimeRange


TODAY = date.today()


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def clean_entity_value(value: str) -> str:
    value = value.strip()
    value = re.sub(r"^(de|del|la|el|los|las)\s+", "", value, flags=re.IGNORECASE)
    value = re.sub(r"\s+", " ", value)
    return value.title()


def detect_metric(text: str) -> Optional[str]:
    if "ventas" in text or "venta" in text:
        return "vr_vta_sin_iva_pesos"
    if "unidades" in text or "cantidad" in text:
        return "cantidad"
    if "descuento" in text or "descuentos" in text:
        return "descuentos_pesos"
    if "iva" in text:
        return "iva_pesos"
    if "utilidad" in text:
        return "vr_utilidad_pesos"
    if "costo" in text:
        return "costo_vta_pesos"
    if "precio" in text and "sin iva" in text:
        return "precio_vta_sin_iva_pesos"
    if "margen" in text:
        return "vr_imp_margens"
    return None


def detect_dimensions(text: str) -> List[str]:
    dimensions: List[str] = []

    candidates = {
        "familia": "familia",
        "subfamilia": "subfamilia",
        "marca": "marca",
        "proveedor": "proveedor",
        "cliente": "cliente",
        "ciudad": "ciudad",
        "zona": "zona",
        "canal": "canal",
        "almacen": "almacen",
        "item": "item",
        "documento": "documento",
    }

    for key, value in candidates.items():
        if key in text:
            dimensions.append(value)

    return dimensions


def detect_mode(text: str) -> str:
    if any(token in text for token in ["detalle", "detallado", "registro a registro"]):
        return "DETAIL"

    if "reporte" in text and not any(
        token in text
        for token in [
            "por familia",
            "por subfamilia",
            "por marca",
            "por proveedor",
            "por ciudad",
            "por zona",
            "por canal",
            "por almacen",
            "por almacén",
            "agrupado",
            "resumen",
        ]
    ):
        return "DETAIL"

    return "AGGREGATED"


def parse_last_n_days(text: str) -> Optional[TimeRange]:
    match = re.search(r"(ultimos|últimos)\s+(\d+)\s+d[ií]as", text)
    if not match:
        return None

    days = int(match.group(2))
    start = TODAY - timedelta(days=days - 1)
    end = TODAY
    return TimeRange(start=start.isoformat(), end=end.isoformat())


def parse_today(text: str) -> Optional[TimeRange]:
    if "hoy" in text:
        return TimeRange(start=TODAY.isoformat(), end=TODAY.isoformat())
    return None


def parse_yesterday(text: str) -> Optional[TimeRange]:
    if "ayer" in text:
        d = TODAY - timedelta(days=1)
        return TimeRange(start=d.isoformat(), end=d.isoformat())
    return None


def parse_this_month(text: str) -> Optional[TimeRange]:
    if "este mes" in text:
        start = TODAY.replace(day=1)
        end = TODAY
        return TimeRange(start=start.isoformat(), end=end.isoformat())
    return None


def parse_month_year(text: str) -> Optional[TimeRange]:
    months = {
        "enero": 1,
        "febrero": 2,
        "marzo": 3,
        "abril": 4,
        "mayo": 5,
        "junio": 6,
        "julio": 7,
        "agosto": 8,
        "septiembre": 9,
        "setiembre": 9,
        "octubre": 10,
        "noviembre": 11,
        "diciembre": 12,
    }

    for month_name, month_num in months.items():
        match = re.search(rf"{month_name}\s+(\d{{4}})", text)
        if match:
            year = int(match.group(1))
            start = date(year, month_num, 1)

            if month_num == 12:
                next_month = date(year + 1, 1, 1)
            else:
                next_month = date(year, month_num + 1, 1)

            end = next_month - timedelta(days=1)
            return TimeRange(start=start.isoformat(), end=end.isoformat())

    return None


def detect_time_range(text: str) -> Optional[TimeRange]:
    parsers = [
        parse_last_n_days,
        parse_today,
        parse_yesterday,
        parse_this_month,
        parse_month_year,
    ]

    for parser in parsers:
        result = parser(text)
        if result:
            return result

    return None


def detect_filters(text: str) -> List[FilterItem]:
    # 1. centro de operación / centro de operacion
    match = re.search(
        r"centro\s+de\s+operaci[oó]n(?:\s+de)?\s+([a-zA-Z0-9_\- ]+)",
        text
    )
    if match:
        value = clean_entity_value(match.group(1))
        return [FilterItem(field="almacen", operator="LIKE", value=f"%{value}%")]

    # 2. almacén / almacen
    match = re.search(r"almac[eé]n\s+([a-zA-Z0-9_\- ]+)", text)
    if match:
        value = clean_entity_value(match.group(1))
        return [FilterItem(field="almacen", operator="LIKE", value=f"%{value}%")]

    # 3. valores conocidos
    known_values = {
        "barranquilla": ("ciudad", "Barranquilla"),
        "bogota": ("ciudad", "Bogotá"),
        "bogotá": ("ciudad", "Bogotá"),
        "medellin": ("ciudad", "Medellín"),
        "medellín": ("ciudad", "Medellín"),
        "prado": ("almacen", "Prado"),
    }

    for token, (field, value) in known_values.items():
        if token in text:
            return [FilterItem(field=field, operator="=", value=value)]

    return []


def parse_user_request(user_text: str) -> ReportRequest:
    text = normalize_text(user_text)

    return ReportRequest(
        natural_language_request=user_text,
        metric=detect_metric(text),
        dimensions=detect_dimensions(text),
        filters=detect_filters(text),
        time_range=detect_time_range(text),
        dataset_mode=detect_mode(text),
    )