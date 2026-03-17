from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "dba_mcp_agent")
    app_env: str = os.getenv("APP_ENV", "dev")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    db_driver: str = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
    db_server: str = os.getenv("DB_SERVER", "localhost")
    db_port: int = int(os.getenv("DB_PORT", "1433"))
    db_database: str = os.getenv("DB_DATABASE", "datamart_ventas")
    db_username: str = os.getenv("DB_USERNAME", "sa")
    db_password: str = os.getenv("DB_PASSWORD", "")
    db_trust_server_certificate: str = os.getenv("DB_TRUST_SERVER_CERTIFICATE", "yes")

    default_id_cia: int = int(os.getenv("DEFAULT_ID_CIA", "1"))
    default_model: str = os.getenv("DEFAULT_MODEL", "gemini-2.0-flash")

    data_dir: str = os.getenv("DATA_DIR", "./data")
    support_api_host: str = os.getenv("SUPPORT_API_HOST", "0.0.0.0")
    support_api_port: int = int(os.getenv("SUPPORT_API_PORT", "8080"))


settings = Settings()