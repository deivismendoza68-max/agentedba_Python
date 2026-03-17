from __future__ import annotations

from google.adk.agents import LlmAgent
from app.infra.config import settings


with open("app/prompts/intake_prompt.txt", "r", encoding="utf-8") as f:
    INTAKE_PROMPT = f.read()


intake_agent = LlmAgent(
    name="intake_agent",
    model=settings.default_model,
    instruction=INTAKE_PROMPT,
    description="Analiza la solicitud del usuario y la convierte en una solicitud estructurada.",
)