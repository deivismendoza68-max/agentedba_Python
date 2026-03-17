from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from app.infra.config import settings


def load_json_file(filename: str) -> Dict[str, Any]:
    path = Path(settings.data_dir) / filename
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_rules() -> Dict[str, Any]:
    return load_json_file("reglas.json")


def load_schema() -> Dict[str, Any]:
    return load_json_file("db_config_docs.json")


def load_protocol() -> Dict[str, Any]:
    return load_json_file("protocolo_conversacional.json")