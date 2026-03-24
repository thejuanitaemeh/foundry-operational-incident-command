"""
NHS Operational Incident Command — Multi-Agent Workflow

A sequential multi-agent workflow deployed as a hosted agent on Microsoft Foundry.
Three specialised agents process operational incident data in sequence:

  1. Situation Assessment Agent  → extracts key facts and OPEL level
  2. Impact & Risk Agent         → assesses impacts and escalation thresholds
  3. Action & Coordination Agent → produces action plan and SITREP

Each agent builds on the output of the previous one. Context is passed
explicitly between agents via accumulated message history, avoiding
reliance on previous_response_id chaining.
"""

import logging
import os
import time

from dotenv import load_dotenv

load_dotenv(override=False)

from azure.ai.agentserver.core import FoundryCBAgent, AgentRunContext
from azure.ai.agentserver.core.models import projects as project_models
from azure.ai.projects.aio import AIProjectClient

from instructions import (
    ACTION_AGENT_INSTRUCTIONS,
    RISK_AGENT_INSTRUCTIONS,
    SITUATION_AGENT_INSTRUCTIONS,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("nhs-incident-command")

# Agent pipeline definition: name, instructions, in execution order
AGENTS = [
    ("SituationAssessment", SITUATION_AGENT_INSTRUCTIONS),
    ("ImpactAndRisk", RISK_AGENT_INSTRUCTIONS),
    ("ActionAndCoordination", ACTION_AGENT_INSTRUCTIONS),
]


class NHSIncidentCommandAgent(FoundryCBAgent):
    """Hosted agent that runs a 3-stage sequential workflow using direct
    chat completion calls. Each agent receives the full accumulated context
    from prior agents, avoiding ``previous_response_id`` chaining.
    """

    def __init__(self):
        super().__init__()
        self._model = os.getenv("FOUNDRY_MODEL_DEPLOYMENT_NAME", "gpt-4o-mini")
        self._ai_client = AIProjectClient(
            endpoint=self._project_endpoint, credential=self.credentials
        )

    async def _get_inference_client(self):
        """Get an AsyncOpenAI client via the azure-ai-projects SDK."""
        return self._ai_client.get_openai_client()

    def _extract_user_input(self, context: AgentRunContext) -> str:
        """Extract plain text from the request input."""
        raw_input = context.request.get("input", [])
        if isinstance(raw_input, str):
            return raw_input
        parts = []
        for item in raw_input:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                content = item.get("content", "")
                if isinstance(content, str):
                    parts.append(content)
                elif isinstance(content, list):
                    for c in content:
                        if isinstance(c, dict) and c.get("type") in ("text", "input_text"):
                            parts.append(c.get("text", ""))
        return "\n".join(parts)

    async def agent_run(self, context: AgentRunContext):
        """Run the 3-agent sequential workflow."""
        user_input = self._extract_user_input(context)
        logger.info("Received incident report (%d chars)", len(user_input))

        client = await self._get_inference_client()
        output_items = []
        accumulated = user_input

        for agent_name, instructions in AGENTS:
            logger.info("Running agent: %s", agent_name)
            try:
                completion = await client.chat.completions.create(
                    model=self._model,
                    messages=[
                        {"role": "system", "content": instructions},
                        {"role": "user", "content": accumulated},
                    ],
                )
                agent_output = completion.choices[0].message.content or ""
                logger.info("Agent %s produced %d chars", agent_name, len(agent_output))
            except Exception:
                logger.exception("Agent %s failed", agent_name)
                raise

            # Build output item matching the responses API format
            item_id = context.id_generator.generate("msg")
            output_items.append({
                "type": "message",
                "id": item_id,
                "role": "assistant",
                "status": "completed",
                "content": [{"type": "output_text", "text": agent_output}],
            })

            # Accumulate context for the next agent
            accumulated += f"\n\n--- {agent_name} Output ---\n\n{agent_output}"

        agent_id = context.get_agent_id_object()
        conversation = context.get_conversation_object()

        return project_models.Response({
            "object": "response",
            "id": context.response_id,
            "agent": agent_id,
            "conversation": conversation,
            "metadata": context.request.get("metadata"),
            "created_at": int(time.time()),
            "status": "completed",
            "output": output_items,
        })


def main():
    """Start the hosted agent HTTP server on port 8088."""
    logger.info("Starting NHS Operational Incident Command Agent")
    NHSIncidentCommandAgent().run()


if __name__ == "__main__":
    main()
