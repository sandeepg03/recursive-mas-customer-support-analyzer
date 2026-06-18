"""Sentiment analysis agent for customer support tickets."""

import logging
from typing import Any

from llm.gemini_service import GeminiService
from models.schemas import SentimentOutput

logger = logging.getLogger(__name__)

SENTIMENT_PROMPT = """You are a sentiment analysis specialist for customer support tickets.

Analyze the following customer support ticket and determine the overall sentiment.

Respond with ONLY a JSON object in this exact format:
{"sentiment": "<Positive|Negative|Neutral>"}

Rules:
- "Positive" if the customer expresses satisfaction, gratitude, or happiness.
- "Negative" if the customer expresses frustration, anger, dissatisfaction, or urgency.
- "Neutral" if the tone is informational or neither positive nor negative.

Ticket:
"""


class SentimentAgent:
    """Analyzes customer sentiment from support ticket text."""

    def __init__(self, gemini_service: GeminiService) -> None:
        self._llm = gemini_service
        self.name = "Sentiment Agent"

    def analyze(self, ticket: str, previous_outputs: str = "") -> dict[str, Any]:
        """Analyze sentiment of a ticket.

        Args:
            ticket: The raw ticket text.
            previous_outputs: Optional previous agent outputs (used in traditional flow).

        Returns:
            Dictionary with 'output', 'tokens_used', 'estimated', and 'input_length'.
        """
        logger.info("SentimentAgent analyzing ticket...")

        context = ticket
        if previous_outputs:
            context = f"Ticket:\n{ticket}\n\nPrevious Analysis:\n{previous_outputs}"

        result = self._llm.generate(
            prompt=SENTIMENT_PROMPT,
            context=context,
        )

        try:
            output = SentimentOutput(**result["response"])
        except Exception as e:
            logger.warning("Failed to parse sentiment output: %s. Using fallback.", e)
            output = SentimentOutput(sentiment="Neutral")

        return {
            "output": output.model_dump(),
            "tokens_used": result["tokens_used"],
            "estimated": result["estimated"],
            "input_length": result["input_length"],
        }
