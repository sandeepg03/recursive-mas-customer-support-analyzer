"""Category classification agent for customer support tickets."""

import logging
from typing import Any

from llm.gemini_service import GeminiService
from models.schemas import CategoryOutput

logger = logging.getLogger(__name__)

CATEGORY_PROMPT = """You are a category classification specialist for customer support tickets.

Analyze the following customer support ticket and assign the most appropriate category.

Respond with ONLY a JSON object in this exact format:
{"category": "<category_name>"}

Available categories:
- "Billing" — Payment issues, charges, refunds, invoices, pricing.
- "Technical" — Bugs, errors, crashes, login problems, app/website issues.
- "Shipping" — Delivery tracking, lost packages, shipping delays.
- "Account" — Account access, profile changes, subscription management.
- "Product" — Product quality, returns, exchanges, product information.
- "General" — Feedback, suggestions, general inquiries.

Ticket:
"""


class CategoryAgent:
    """Classifies a support ticket into a predefined category."""

    def __init__(self, gemini_service: GeminiService) -> None:
        self._llm = gemini_service
        self.name = "Category Agent"

    def analyze(self, ticket: str, previous_outputs: str = "") -> dict[str, Any]:
        """Classify the category of a ticket.

        Args:
            ticket: The raw ticket text.
            previous_outputs: Optional previous agent outputs (used in traditional flow).

        Returns:
            Dictionary with 'output', 'tokens_used', 'estimated', and 'input_length'.
        """
        logger.info("CategoryAgent analyzing ticket...")

        context = ticket
        if previous_outputs:
            context = f"Ticket:\n{ticket}\n\nPrevious Analysis:\n{previous_outputs}"

        result = self._llm.generate(
            prompt=CATEGORY_PROMPT,
            context=context,
        )

        try:
            output = CategoryOutput(**result["response"])
        except Exception as e:
            logger.warning("Failed to parse category output: %s. Using fallback.", e)
            output = CategoryOutput(category="General")

        return {
            "output": output.model_dump(),
            "tokens_used": result["tokens_used"],
            "estimated": result["estimated"],
            "input_length": result["input_length"],
        }
