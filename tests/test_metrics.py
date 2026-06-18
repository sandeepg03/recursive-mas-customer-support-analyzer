"""Unit tests for the MetricsTracker."""

from metrics.metrics_tracker import MetricsTracker


class TestMetricsTracker:
    def test_initial_state(self) -> None:
        tracker = MetricsTracker()
        metrics = tracker.get_metrics()
        assert metrics.tokens == 0
        assert metrics.calls == 0
        assert metrics.time == 0.0
        assert metrics.communication_flow == []
        assert metrics.max_context_size == 0
        assert metrics.estimated is False

    def test_record_call(self) -> None:
        tracker = MetricsTracker()
        tracker.record_call(
            tokens=100,
            input_length=200,
            estimated=False,
            source="Agent A",
            target="Agent B",
        )
        metrics = tracker.get_metrics()
        assert metrics.tokens == 100
        assert metrics.calls == 1
        assert metrics.max_context_size == 200
        assert len(metrics.communication_flow) == 1
        assert "Agent A" in metrics.communication_flow[0]
        assert "Agent B" in metrics.communication_flow[0]

    def test_multiple_calls_accumulate(self) -> None:
        tracker = MetricsTracker()
        tracker.record_call(tokens=100, input_length=200, source="A", target="B")
        tracker.record_call(tokens=150, input_length=300, source="B", target="C")
        metrics = tracker.get_metrics()
        assert metrics.tokens == 250
        assert metrics.calls == 2
        assert metrics.max_context_size == 300
        assert len(metrics.communication_flow) == 2

    def test_estimated_flag_sticky(self) -> None:
        tracker = MetricsTracker()
        tracker.record_call(tokens=100, input_length=50, estimated=False)
        tracker.record_call(tokens=100, input_length=50, estimated=True)
        assert tracker.get_metrics().estimated is True

    def test_add_communication(self) -> None:
        tracker = MetricsTracker()
        tracker.add_communication("Root", "Coordinator")
        metrics = tracker.get_metrics()
        assert len(metrics.communication_flow) == 1
        assert metrics.calls == 0  # No LLM call recorded

    def test_set_time(self) -> None:
        tracker = MetricsTracker()
        tracker.set_time(3.1415)
        assert tracker.get_metrics().time == 3.1415

    def test_reset(self) -> None:
        tracker = MetricsTracker()
        tracker.record_call(tokens=100, input_length=200, source="A", target="B")
        tracker.set_time(5.0)
        tracker.reset()
        metrics = tracker.get_metrics()
        assert metrics.tokens == 0
        assert metrics.calls == 0
        assert metrics.time == 0.0
        assert metrics.communication_flow == []

    def test_repr(self) -> None:
        tracker = MetricsTracker()
        assert "MetricsTracker" in repr(tracker)
