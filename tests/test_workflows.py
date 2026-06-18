"""Integration tests for Traditional and Recursive workflows."""

import os
import pytest
from traditional.traditional_workflow import TraditionalWorkflow
from recursive.root_agent import RecursiveWorkflow


@pytest.fixture(autouse=True)
def unset_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


class TestTraditionalWorkflow:
    def test_billing_ticket(self, billing_ticket: str) -> None:
        workflow = TraditionalWorkflow()
        result = workflow.run(billing_ticket)
        assert result.result.category == "Billing"
        assert result.result.priority == "High"
        assert result.result.sentiment == "Negative"
        assert result.result.recommended_team == "Payments Team"
        assert result.metrics.calls == 5  # 4 agents + 1 summary
        assert result.metrics.tokens > 0
        assert len(result.metrics.communication_flow) == 5

    def test_communication_flow_order(self, billing_ticket: str) -> None:
        workflow = TraditionalWorkflow()
        result = workflow.run(billing_ticket)
        flow = result.metrics.communication_flow
        assert "Sentiment Agent" in flow[0]
        assert "Priority Agent" in flow[1]
        assert "Category Agent" in flow[2]
        assert "Resolution Agent" in flow[3]
        assert "Summary" in flow[4]


class TestRecursiveWorkflow:
    def test_billing_ticket(self, billing_ticket: str) -> None:
        workflow = RecursiveWorkflow()
        result = workflow.run(billing_ticket)
        assert result.result.category == "Billing"
        assert result.result.priority == "High"
        assert result.result.sentiment == "Negative"
        assert result.result.recommended_team == "Payments Team"
        assert result.metrics.calls == 5  # 4 agents + 1 summary
        assert result.metrics.tokens > 0

    def test_communication_flow_has_hierarchy(self, billing_ticket: str) -> None:
        workflow = RecursiveWorkflow()
        result = workflow.run(billing_ticket)
        flow = result.metrics.communication_flow
        # Root dispatches to coordinators
        flow_text = " ".join(flow)
        assert "Root" in flow_text
        assert "Customer Coordinator" in flow_text
        assert "Business Coordinator" in flow_text

    def test_context_smaller_than_traditional(self, billing_ticket: str) -> None:
        trad = TraditionalWorkflow().run(billing_ticket)
        rec = RecursiveWorkflow().run(billing_ticket)
        assert rec.metrics.max_context_size <= trad.metrics.max_context_size

    def test_both_produce_same_categories(self, billing_ticket: str) -> None:
        trad = TraditionalWorkflow().run(billing_ticket)
        rec = RecursiveWorkflow().run(billing_ticket)
        assert trad.result.category == rec.result.category
        assert trad.result.priority == rec.result.priority
        assert trad.result.sentiment == rec.result.sentiment
