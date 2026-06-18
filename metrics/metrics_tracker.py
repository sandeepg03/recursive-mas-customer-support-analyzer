"""Metrics tracker for monitoring agent workflow performance."""

import logging
from typing import Optional

from models.schemas import MetricsData

logger = logging.getLogger(__name__)


class MetricsTracker:
    """Tracks tokens, calls, time, communication flow, and context sizes.

    Thread-safe accumulator for workflow execution metrics.
    """

    def __init__(self) -> None:
        self._tokens: int = 0
        self._calls: int = 0
        self._time: float = 0.0
        self._communication_flow: list[str] = []
        self._max_context_size: int = 0
        self._estimated: bool = False

    def record_call(
        self,
        tokens: int,
        input_length: int,
        estimated: bool = False,
        source: str = "",
        target: str = "",
    ) -> None:
        """Record a single LLM call.

        Args:
            tokens: Number of tokens used.
            input_length: Length of the input context in characters.
            estimated: Whether the token count is estimated.
            source: Source agent/node name.
            target: Target agent/node name.
        """
        self._tokens += tokens
        self._calls += 1
        self._max_context_size = max(self._max_context_size, input_length)

        if estimated:
            self._estimated = True

        if source and target:
            flow_step = f"{source} \u2192 {target}"
            self._communication_flow.append(flow_step)
            logger.debug("Recorded communication: %s", flow_step)

    def add_communication(self, source: str, target: str) -> None:
        """Add a communication flow step without recording an LLM call."""
        flow_step = f"{source} \u2192 {target}"
        self._communication_flow.append(flow_step)

    def set_time(self, elapsed: float) -> None:
        """Set the total execution time."""
        self._time = round(elapsed, 4)

    def get_metrics(self) -> MetricsData:
        """Return collected metrics as a MetricsData model."""
        return MetricsData(
            tokens=self._tokens,
            calls=self._calls,
            time=self._time,
            communication_flow=self._communication_flow.copy(),
            max_context_size=self._max_context_size,
            estimated=self._estimated,
        )

    def reset(self) -> None:
        """Reset all tracked metrics."""
        self._tokens = 0
        self._calls = 0
        self._time = 0.0
        self._communication_flow.clear()
        self._max_context_size = 0
        self._estimated = False

    def __repr__(self) -> str:
        return (
            f"MetricsTracker(tokens={self._tokens}, calls={self._calls}, "
            f"time={self._time:.4f}s, max_context={self._max_context_size})"
        )
