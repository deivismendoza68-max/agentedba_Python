from __future__ import annotations

import json
from typing import Any, Dict

from app.domain.request_model import ReportRequest
from app.infra.logging import setup_logging
from app.mcp_server.tools.build_sql_query import build_sql_query
from app.mcp_server.tools.resolve_dimension_value import resolve_dimension_value
from app.mcp_server.tools.validate_report_request import validate_report_request
from app.parsing.request_parser import parse_user_request


def run_request(user_text: str) -> Dict[str, Any]:
    request: ReportRequest = parse_user_request(user_text)

    validation = validate_report_request(request)
    if validation["type"] != "VALID_REPORT_REQUEST":
        return validation

    normalized_request = ReportRequest(**validation["payload"]["request"])
    resolution_plan = resolve_dimension_value(normalized_request)
    sql_result = build_sql_query(normalized_request)

    return {
        "type": "PIPELINE_RESULT",
        "request_interpreted": normalized_request.model_dump(),
        "dimension_resolution_plan": resolution_plan,
        "sql_result": sql_result,
    }


def print_sql_clean(result: Dict[str, Any]) -> None:
    sql_text = result.get("sql_result", {}).get("payload", {}).get("sql")

    if sql_text:
        print("\n" + "=" * 80)
        print("SQL GENERADO")
        print("=" * 80)
        print(sql_text)
        print("=" * 80 + "\n")


def interactive_cli() -> None:
    print("Escribe una pregunta (o 'salir' para terminar):")

    while True:
        try:
            user_text = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo...")
            break

        if not user_text:
            print("⚠️ Escribe una consulta válida.")
            continue

        if len(user_text) < 5:
            print("⚠️ Entrada demasiado corta.")
            continue

        if user_text.lower() in {"salir", "exit", "q", "quit"}:
            print("Saliendo...")
            break

        try:
            result = run_request(user_text)

            print(json.dumps(result, indent=2, ensure_ascii=False))
            print_sql_clean(result)

        except Exception as e:
            print(f"\n[ERROR] {e}\n")


if __name__ == "__main__":
    setup_logging()
    interactive_cli()