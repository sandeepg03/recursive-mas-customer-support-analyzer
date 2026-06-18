"""Root Agent for the RecursiveMAS hierarchy.

Orchestrates the Customer Coordinator and Business Coordinator,
then merges their outputs into the final analysis schema.
"""

import json
import logging

from llm.gemini_service import GeminiService
from metrics.metrics_tracker import MetricsTracker
from metrics.timer import Timer
from models.schemas import AnalysisResult, WorkflowResult
from recursive.customer_coordinator import CustomerCoordinator
from recursive.business_coordinator import BusinessCoordinator

logger = logging.getLogger(__name__)

SUMMARY_PROMPT = """You are a customer support analyst. Given the following ticket and analysis results, write a brief one-sentence summary.

Respond with ONLY a JSON object in this exact format:
{"summary": "<brief summary>"}

"""


class RecursiveWorkflow:
    """RecursiveMAS: hierarchical workflow with minimal context passing.

    Hierarchy:
        Root
        ├── Customer Coordinator
        │   ├── Sentiment Agent (ticket only)
        │   └── Priority Agent (ticket only)
        └── Business Coordinator
            ├── Category Agent (ticket only)
            └── Resolution Agent (ticket + category)
    """

    def __init__(self) -> None:
        self._llm = GeminiService()
        self._customer_coord = CustomerCoordinator(self._llm)
        self._business_coord = BusinessCoordinator(self._llm)

    def run(self, ticket: str) -> WorkflowResult:
        """Execute the recursive hierarchical workflow.

        Args:
            ticket: The customer support ticket text.

        Returns:
            WorkflowResult containing the analysis and metrics.
        """
        logger.info("Starting RecursiveMAS workflow")
        tracker = MetricsTracker()
        timer = Timer()

        with timer:
            # Dispatch to Customer Coordinator
            tracker.add_communication("Root", "Customer Coordinator")
            customer_outputs = self._customer_coord.coordinate(ticket, tracker)

            # Dispatch to Business Coordinator
            tracker.add_communication("Root", "Business Coordinator")
            business_outputs = self._business_coord.coordinate(ticket, tracker)

            # Merge outputs at Root level
            all_outputs = {**customer_outputs, **business_outputs}

            # Generate summary
            summary_context = f"Ticket:\n{ticket}\n\nAnalysis:\n{json.dumps(all_outputs, indent=2)}"
            summary_response = self._llm.generate(
                prompt=SUMMARY_PROMPT,
                context=summary_context,
            )
            tracker.record_call(
                tokens=summary_response["tokens_used"],
                input_length=summary_response["input_length"],
                estimated=summary_response["estimated"],
                source="Root",
                target="Summary",
            )
            summary_text = summary_response["response"].get("summary", "Ticket analyzed and routed.")

        tracker.set_time(timer.elapsed)

        result = AnalysisResult(
            category=all_outputs.get("category", "General"),
            priority=all_outputs.get("priority", "Medium"),
            sentiment=all_outputs.get("sentiment", "Neutral"),
            recommended_team=all_outputs.get("recommended_team", "General Support Team"),
            summary=summary_text,
        )

        logger.info("RecursiveMAS workflow completed in %.4fs", timer.elapsed)
        return WorkflowResult(result=result, metrics=tracker.get_metrics())