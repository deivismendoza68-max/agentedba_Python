from app.domain.request_model import FilterItem, ReportRequest, TimeRange
from app.mcp_server.tools.resolve_dimension_value import resolve_dimension_value


def test_resolution_plan():
    request = ReportRequest(
        natural_language_request="ventas en barranquilla enero 2026",
        metric="ventas",
        dimensions=["familia"],
        filters=[FilterItem(field="ciudad", operator="=", value="Barranquilla")],
        time_range=TimeRange(start="2026-01-01", end="2026-01-31"),
        id_cia=1,
    )

    result = resolve_dimension_value(request)
    assert result["type"] == "DIMENSION_RESOLUTION_PLAN"
    assert len(result["payload"]["resolutions"]) == 1