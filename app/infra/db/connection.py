from __future__ import annotations

import pyodbc
from app.infra.config import settings


def build_connection_string() -> str:
    return (
        f"DRIVER={{{settings.db_driver}}};"
        f"SERVER={settings.db_server},{settings.db_port};"
        f"DATABASE={settings.db_database};"
        f"UID={settings.db_username};"
        f"PWD={settings.db_password};"
        f"TrustServerCertificate={settings.db_trust_server_certificate};"
    )


def get_connection() -> pyodbc.Connection:
    conn_str = build_connection_string()
    return pyodbc.connect(conn_str)