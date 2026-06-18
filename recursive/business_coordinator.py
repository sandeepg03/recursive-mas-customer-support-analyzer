"""Business Coordinator for the RecursiveMAS hierarchy.

Coordinates the Category and Resolution agents. Category receives only the
ticket. Resolution receives the ticket plus category output for consistent
team recommendations.
"""

import json
import logging
from typing import Any

from agents.category_agent import CategoryAgent
from agents.resolution_agent import ResolutionAgent
from llm.gemini_service import GeminiService
from metrics.metrics_tracker import MetricsTracker

logger = logging.getLogger(__name__)


class BusinessCoordinator:
    """Coordinates business-facing analysis agents.

    Children:
    - Category Agent: receives ticket only
    - Resolution Agent: receives ticket + category output
    """

    def __init__(self, gemini_service: GeminiService) -> None:
        self._category = CategoryAgent(gemini_service)
        self._resolution = ResolutionAgent(gemini_service)
        self.name = "Business Coordinator"

    def coordinate(self, ticket: str, tracker: MetricsTracker) -> dict[str, Any]:
        """Run child agents and aggregate results.

        Args:
            ticket: The raw ticket text.
            tracker: Metrics tracker instance.

        Returns:
            Aggregated dict with category and recommended_team outputs.
        """
        logger.info("BusinessCoordinator coordinating child agents")

        # Category Agent — receives only the ticket
        category_result = self._category.analyze(ticket)
        tracker.record_call(
            tokens=category_result["tokens_used"],
            input_length=category_result["input_length"],
            estimated=category_result["estimated"],
            source="Business Coordinator",
            target="Category Agent",
        )

        # Resolution Agent — receives ticket + category for consistent routing
        category_context = json.dumps(category_result["output"])
        resolution_result = self._resolution.analyze(
            ticket, previous_outputs=category_context
        )
        tracker.record_call(
            tokens=resolution_result["tokens_used"],
            input_length=resolution_result["input_length"],
            estimated=resolution_result["estimated"],
            source="Business Coordinator",
            target="Resolution Agent",
        )

        aggregated = {
            **category_result["output"],
            **resolution_result["output"],
        }
        logger.info("BusinessCoordinator aggregated: %s", aggregated)
        return aggregated
