from __future__ import annotations

from typing import Any, Dict


def get_kpis_catalog() -> Dict[str, Any]:
    return {
        "ventas": {
            "expression": "SUM(f.vr_vta_sin_iva_pesos)",
            "type": "decimal",
            "description": "Ventas netas sin IVA en pesos COP",
        },
        "unidades": {
            "expression": "SUM(f.cantidad)",
            "type": "decimal",
            "description": "Cantidad total vendida",
        },
        "documentos": {
            "expression": "COUNT_BIG(*)",
            "type": "integer",
            "description": "Cantidad de registros/documentos",
        },
    }