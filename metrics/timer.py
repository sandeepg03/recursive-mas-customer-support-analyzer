"""Execution timer utility for measuring workflow performance."""

import time
from typing import Optional


class Timer:
    """Simple timer for measuring execution duration.

    Can be used as a context manager or manually with start/stop.
    """

    def __init__(self) -> None:
        self._start_time: Optional[float] = None
        self._end_time: Optional[float] = None

    def start(self) -> "Timer":
        """Start the timer."""
        self._start_time = time.time()
        self._end_time = None
        return self

    def stop(self) -> float:
        """Stop the timer and return elapsed time in seconds."""
        if self._start_time is None:
            raise RuntimeError("Timer has not been started.")
        self._end_time = time.time()
        return self.elapsed

    @property
    def elapsed(self) -> float:
        """Get elapsed time in seconds."""
        if self._start_time is None:
            return 0.0
        end = self._end_time if self._end_time is not None else time.time()
        return round(end - self._start_time, 4)

    def __enter__(self) -> "Timer":
        self.start()
        return self

    def __exit__(self, *args: object) -> None:
        self.stop()

    def __repr__(self) -> str:
        return f"Timer(elapsed={self.elapsed:.4f}s)"
