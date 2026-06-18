"""Unit tests for the Timer utility."""

import time
import pytest
from metrics.timer import Timer


class TestTimer:
    def test_basic_timing(self) -> None:
        timer = Timer()
        timer.start()
        time.sleep(0.05)
        elapsed = timer.stop()
        assert elapsed >= 0.04  # Allow small variance
        assert elapsed < 1.0

    def test_context_manager(self) -> None:
        with Timer() as timer:
            time.sleep(0.05)
        assert timer.elapsed >= 0.04
        assert timer.elapsed < 1.0

    def test_elapsed_before_start(self) -> None:
        timer = Timer()
        assert timer.elapsed == 0.0

    def test_stop_before_start_raises(self) -> None:
        timer = Timer()
        with pytest.raises(RuntimeError):
            timer.stop()

    def test_repr(self) -> None:
        timer = Timer()
        assert "Timer" in repr(timer)
        assert "elapsed" in repr(timer)
