from __future__ import annotations

from google.adk.agents import SequentialAgent

from app.agents.intake_agent import intake_agent
from app.agents.sql_builder_agent import sql_builder_agent


root_agent = SequentialAgent(
    name="root_dba_agent",
    description="Orquesta intake y construcción de SQL para el datamart de ventas.",
    sub_agents=[intake_agent, sql_builder_agent],
)