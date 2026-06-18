"""Priority classification agent for customer support tickets."""

import logging
from typing import Any

from llm.gemini_service import GeminiService
from models.schemas import PriorityOutput

logger = logging.getLogger(__name__)

PRIORITY_PROMPT = """You are a priority classification specialist for customer support tickets.

Analyze the following customer support ticket and determine the priority level.

Respond with ONLY a JSON object in this exact format:
{"priority": "<Low|Medium|High|Critical>"}

Rules:
- "Critical" for service outages, security breaches, or total system failures.
- "High" for financial issues (duplicate charges, refunds), data loss, or urgent unresolved complaints.
- "Medium" for feature requests, minor bugs, or general complaints.
- "Low" for informational queries, feedback, or non-urgent requests.

Ticket:
"""


class PriorityAgent:
    """Classifies the priority level of a support ticket."""

    def __init__(self, gemini_service: GeminiService) -> None:
        self._llm = gemini_service
        self.name = "Priority Agent"

    def analyze(self, ticket: str, previous_outputs: str = "") -> dict[str, Any]:
        """Classify priority of a ticket.

        Args:
            ticket: The raw ticket text.
            previous_outputs: Optional previous agent outputs (used in traditional flow).

        Returns:
            Dictionary with 'output', 'tokens_used', 'estimated', and 'input_length'.
        """
        logger.info("PriorityAgent analyzing ticket...")

        context = ticket
        if previous_outputs:
            context = f"Ticket:\n{ticket}\n\nPrevious Analysis:\n{previous_outputs}"

        result = self._llm.generate(
            prompt=PRIORITY_PROMPT,
            context=context,
        )

        try:
            output = PriorityOutput(**result["response"])
        except Exception as e:
            logger.warning("Failed to parse priority output: %s. Using fallback.", e)
            output = PriorityOutput(priority="Medium")

        return {
            "output": output.model_dump(),
            "tokens_used": result["tokens_used"],
            "estimated": result["estimated"],
            "input_length": result["input_length"],
        }
