#!/usr/bin/env python3
from __future__ import annotations

import json
from app.main import run_request

# Simular la consulta del usuario
user_text = "quiero un reporte de ventas de los ultimos 5 dias para el centro de operacion prado"
result = run_request(user_text)
print("Resultado completo:")
print(json.dumps(result, indent=2, ensure_ascii=False))