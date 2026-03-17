# DBA MCP Agent

Proyecto de agente DBA para generación de consultas SQL seguras sobre datamart de ventas,
usando ADK + MCP + reglas de negocio.

## Componentes
- Intake Agent: interpreta el lenguaje natural.
- SQL Builder Agent: construye el SQL seguro.
- MCP Server: expone recursos y tools.
- Support API: salud del sistema y triage de errores.

## Instalación
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt