"""Customer Coordinator for the RecursiveMAS hierarchy.

Coordinates the Sentiment and Priority agents, passing only the
raw ticket text to each child agent (no cross-agent context leaking).
"""

import logging
from typing import Any

from agents.sentiment_agent import SentimentAgent
from agents.priority_agent import PriorityAgent
from llm.gemini_service import GeminiService
from metrics.metrics_tracker import MetricsTracker

logger = logging.getLogger(__name__)


class CustomerCoordinator:
    """Coordinates customer-facing analysis agents.

    Children:
    - Sentiment Agent: receives ticket only
    - Priority Agent: receives ticket only
    """

    def __init__(self, gemini_service: GeminiService) -> None:
        self._sentiment = SentimentAgent(gemini_service)
        self._priority = PriorityAgent(gemini_service)
        self.name = "Customer Coordinator"

    def coordinate(self, ticket: str, tracker: MetricsTracker) -> dict[str, Any]:
        """Run child agents and aggregate results.

        Args:
            ticket: The raw ticket text.
            tracker: Metrics tracker instance.

        Returns:
            Aggregated dict with sentiment and priority outputs.
        """
        logger.info("CustomerCoordinator coordinating child agents")

        # Sentiment Agent — receives only the ticket
        sentiment_result = self._sentiment.analyze(ticket)
        tracker.record_call(
            tokens=sentiment_result["tokens_used"],
            input_length=sentiment_result["input_length"],
            estimated=sentiment_result["estimated"],
            source="Customer Coordinator",
            target="Sentiment Agent",
        )

        # Priority Agent — receives only the ticket
        priority_result = self._priority.analyze(ticket)
        tracker.record_call(
            tokens=priority_result["tokens_used"],
            input_length=priority_result["input_length"],
            estimated=priority_result["estimated"],
            source="Customer Coordinator",
            target="Priority Agent",
        )

        aggregated = {
            **sentiment_result["output"],
            **priority_result["output"],
        }
        logger.info("CustomerCoordinator aggregated: %s", aggregated)
        return aggregated
