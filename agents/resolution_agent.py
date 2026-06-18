"""Resolution recommendation agent for customer support tickets."""

import logging
from typing import Any

from llm.gemini_service import GeminiService
from models.schemas import ResolutionOutput

logger = logging.getLogger(__name__)

RESOLUTION_PROMPT = """You are a resolution specialist for customer support tickets.

Based on the ticket and any available category information, recommend the most appropriate team to handle this ticket.

Respond with ONLY a JSON object in this exact format:
{"recommended_team": "<team_name>"}

Available teams:
- "Payments Team" — Handles billing, payment, refund, and invoice issues.
- "Technical Support Team" — Handles bugs, errors, crashes, and technical problems.
- "Logistics Team" — Handles shipping, delivery, and tracking issues.
- "Account Management Team" — Handles account access, profiles, and subscriptions.
- "Product Team" — Handles product quality, returns, and exchanges.
- "General Support Team" — Handles general inquiries and feedback.

Ticket:
"""


class ResolutionAgent:
    """Recommends the appropriate team for ticket resolution."""

    def __init__(self, gemini_service: GeminiService) -> None:
        self._llm = gemini_service
        self.name = "Resolution Agent"

    def analyze(self, ticket: str, previous_outputs: str = "") -> dict[str, Any]:
        """Recommend a resolution team for the ticket.

        Args:
            ticket: The raw ticket text.
            previous_outputs: Optional previous agent outputs (used in traditional flow).

        Returns:
            Dictionary with 'output', 'tokens_used', 'estimated', and 'input_length'.
        """
        logger.info("ResolutionAgent analyzing ticket...")

        context = ticket
        if previous_outputs:
            context = f"Ticket:\n{ticket}\n\nAdditional Context:\n{previous_outputs}"

        result = self._llm.generate(
            prompt=RESOLUTION_PROMPT,
            context=context,
        )

        try:
            output = ResolutionOutput(**result["response"])
        except Exception as e:
            logger.warning("Failed to parse resolution output: %s. Using fallback.", e)
            output = ResolutionOutput(recommended_team="General Support Team")

        return {
            "output": output.model_dump(),
            "tokens_used": result["tokens_used"],
            "estimated": result["estimated"],
            "input_length": result["input_length"],
        }
