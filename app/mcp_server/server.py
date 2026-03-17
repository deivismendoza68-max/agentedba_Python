from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from app.domain.request_model import ReportRequest
from app.mcp_server.resources.kpis_catalog import get_kpis_catalog
from app.mcp_server.tools.build_sql_query import build_sql_query
from app.mcp_server.tools.resolve_dimension_value import resolve_dimension_value
from app.mcp_server.tools.validate_report_request import validate_report_request


app = FastAPI(title="DBA MCP Server", version="1.0.0")


class ResourceResponse(BaseModel):
    resource_name: str
    content: dict


@app.get("/resources/schema")
def read_schema():
    return ResourceResponse(resource_name="schema", content=get_schema_catalog())


@app.get("/resources/rules")
def read_rules():
    return ResourceResponse(resource_name="rules", content=get_rules_catalog())


@app.get("/resources/kpis")
def read_kpis():
    return ResourceResponse(resource_name="kpis", content=get_kpis_catalog())


@app.post("/tools/validate_report_request")
def validate_tool(request: ReportRequest):
    return validate_report_request(request)


@app.post("/tools/resolve_dimension_value")
def resolve_tool(request: ReportRequest):
    return resolve_dimension_value(request)


@app.post("/tools/build_sql_query")
def build_sql_tool(request: ReportRequest):
    return build_sql_query(request)