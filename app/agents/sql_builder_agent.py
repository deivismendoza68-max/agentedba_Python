from __future__ import annotations

from google.adk.agents import LlmAgent
from app.infra.config import settings


with open("app/prompts/sql_builder_prompt.txt", "r", encoding="utf-8") as f:
    SQL_BUILDER_PROMPT = f.read()


sql_builder_agent = LlmAgent(
    name="sql_builder_agent",
    model=settings.default_model,
    instruction=SQL_BUILDER_PROMPT,
    description="Construye SQL seguro a partir de una solicitud estructurada.",
)