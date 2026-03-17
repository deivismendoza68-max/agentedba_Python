from app.domain.request_model import ReportRequest, TimeRange
from app.mcp_server.tools.validate_report_request import validate_report_request


def test_validate_ok():
    request = ReportRequest(
        natural_language_request="ventas por familia enero 2026",
        metric="ventas",
        dimensions=["familia"],
        time_range=TimeRange(start="2026-01-01", end="2026-01-31"),
    )

    result = validate_report_request(request)
    assert result["type"] == "VALID_REPORT_REQUEST"
    assert result["payload"]["request"]["id_cia"] == 1


def test_validate_missing_metric():
    request = ReportRequest(
        natural_language_request="enero 2026 por familia",
        dimensions=["familia"],
        time_range=TimeRange(start="2026-01-01", end="2026-01-31"),
    )

    result = validate_report_request(request)
    assert result["type"] == "MISSING_PARAMS"