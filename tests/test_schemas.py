"""Unit tests for Pydantic models."""

import pytest
from models.schemas import (
    TicketInput,
    SentimentOutput,
    PriorityOutput,
    CategoryOutput,
    ResolutionOutput,
    AnalysisResult,
    MetricsData,
    WorkflowResult,
    ComparisonResponse,
)


class TestTicketInput:
    def test_valid_ticket(self) -> None:
        ticket = TicketInput(ticket="Test ticket")
        assert ticket.ticket == "Test ticket"

    def test_empty_ticket_allowed_by_model(self) -> None:
        ticket = TicketInput(ticket="")
        assert ticket.ticket == ""

    def test_missing_ticket_raises(self) -> None:
        with pytest.raises(Exception):
            TicketInput()  # type: ignore


class TestSentimentOutput:
    @pytest.mark.parametrize("value", ["Positive", "Negative", "Neutral"])
    def test_valid_sentiments(self, value: str) -> None:
        output = SentimentOutput(sentiment=value)
        assert output.sentiment == value


class TestPriorityOutput:
    @pytest.mark.parametrize("value", ["Low", "Medium", "High", "Critical"])
    def test_valid_priorities(self, value: str) -> None:
        output = PriorityOutput(priority=value)
        assert output.priority == value


class TestCategoryOutput:
    def test_valid_category(self) -> None:
        output = CategoryOutput(category="Billing")
        assert output.category == "Billing"


class TestResolutionOutput:
    def test_valid_team(self) -> None:
        output = ResolutionOutput(recommended_team="Payments Team")
        assert output.recommended_team == "Payments Team"


class TestAnalysisResult:
    def test_full_result(self) -> None:
        result = AnalysisResult(
            category="Billing",
            priority="High",
            sentiment="Negative",
            recommended_team="Payments Team",
            summary="Test summary",
        )
        assert result.category == "Billing"
        assert result.summary == "Test summary"

    def test_default_summary(self) -> None:
        result = AnalysisResult(
            category="General",
            priority="Low",
            sentiment="Neutral",
            recommended_team="General Support Team",
        )
        assert result.summary == ""


class TestMetricsData:
    def test_defaults(self) -> None:
        metrics = MetricsData()
        assert metrics.tokens == 0
        assert metrics.calls == 0
        assert metrics.time == 0.0
        assert metrics.communication_flow == []
        assert metrics.max_context_size == 0
        assert metrics.estimated is False

    def test_custom_values(self) -> None:
        metrics = MetricsData(
            tokens=500,
            calls=4,
            time=2.5,
            communication_flow=["A → B", "B → C"],
            max_context_size=300,
            estimated=True,
        )
        assert metrics.tokens == 500
        assert len(metrics.communication_flow) == 2


class TestWorkflowResult:
    def test_composition(self) -> None:
        result = WorkflowResult(
            result=AnalysisResult(
                category="Billing",
                priority="High",
                sentiment="Negative",
                recommended_team="Payments Team",
            ),
            metrics=MetricsData(tokens=100, calls=4),
        )
        assert result.result.category == "Billing"
        assert result.metrics.tokens == 100


class TestComparisonResponse:
    def test_both_workflows(self) -> None:
        wr = WorkflowResult(
            result=AnalysisResult(
                category="Billing",
                priority="High",
                sentiment="Negative",
                recommended_team="Payments Team",
            ),
            metrics=MetricsData(),
        )
        response = ComparisonResponse(traditional=wr, recursive=wr)
        assert response.traditional.result.category == "Billing"
        assert response.recursive.result.category == "Billing"
