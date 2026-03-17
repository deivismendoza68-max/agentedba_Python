from app.domain.request_model import FilterItem, ReportRequest, TimeRange
from app.mcp_server.tools.build_sql_query import build_sql_query


def test_build_sql():
    request = ReportRequest(
        natural_language_request="ventas por familia enero 2026",
        metric="ventas",
        dimensions=["familia"],
        filters=[FilterItem(field="ciudad", operator="=", value="Barranquilla")],
        time_range=TimeRange(start="2026-01-01", end="2026-01-31"),
        dataset_mode="AGGREGATED",
        id_cia=1,
    )

    result = build_sql_query(request)
    assert result["type"] == "SQL_RESULT"
    assert "SELECT" in result["payload"]["sql"].upper()
    assert "GROUP BY" in result["payload"]["sql"].upper()