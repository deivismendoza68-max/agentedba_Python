from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from app.domain.request_model import ReportRequest
from app.mcp_server.loader import load_rules, load_schema
from app.mcp_server.tools.build_sql_query import build_sql_query
from app.mcp_server.tools.resolve_dimension_value import resolve_dimension_value
from app.mcp_server.tools.validate_report_request import validate_report_request
from app.parsing.request_parser import parse_user_request


app = FastAPI(title="DBA MCP Server", version="1.0.0")


class NaturalQuery(BaseModel):
    query: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/resources/schema")
def read_schema():
    return {
        "resource_name": "schema/catalog",
        "content": load_schema(),
    }


@app.get("/resources/rules")
def read_rules():
    return {
        "resource_name": "rules/datamart",
        "content": load_rules(),
    }


@app.post("/tools/validate_report_request")
def validate_tool(request: ReportRequest):
    return validate_report_request(request)


@app.post("/tools/resolve_dimension_value")
def resolve_tool(request: ReportRequest):
    return resolve_dimension_value(request)


@app.post("/tools/build_sql_query")
def build_sql_tool(request: ReportRequest):
    return build_sql_query(request)


@app.post("/query")
def query_tool(payload: NaturalQuery):
    request = parse_user_request(payload.query)

    validation = validate_report_request(request)
    if validation["type"] != "VALID_REPORT_REQUEST":
        return validation

    normalized = ReportRequest(**validation["payload"]["request"])
    resolution_plan = resolve_dimension_value(normalized)
    sql_result = build_sql_query(normalized)

    return {
        "type": "PIPELINE_RESULT",
        "request_interpreted": normalized.model_dump(),
        "dimension_resolution_plan": resolution_plan,
        "sql_result": sql_result,
    }