"""Unit tests for all 4 agents using mock LLM."""

import os
import pytest
from llm.gemini_service import GeminiService
from agents.sentiment_agent import SentimentAgent
from agents.priority_agent import PriorityAgent
from agents.category_agent import CategoryAgent
from agents.resolution_agent import ResolutionAgent


@pytest.fixture(autouse=True)
def unset_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


@pytest.fixture
def llm() -> GeminiService:
    return GeminiService()


class TestSentimentAgent:
    def test_negative_ticket(self, llm: GeminiService, billing_ticket: str) -> None:
        agent = SentimentAgent(llm)
        result = agent.analyze(billing_ticket)
        assert result["output"]["sentiment"] == "Negative"
        assert result["tokens_used"] > 0

    def test_has_name(self, llm: GeminiService) -> None:
        agent = SentimentAgent(llm)
        assert agent.name == "Sentiment Agent"

    def test_returns_required_keys(self, llm: GeminiService, billing_ticket: str) -> None:
        agent = SentimentAgent(llm)
        result = agent.analyze(billing_ticket)
        assert "output" in result
        assert "tokens_used" in result
        assert "estimated" in result
        assert "input_length" in result


class TestPriorityAgent:
    def test_high_priority_ticket(self, llm: GeminiService, billing_ticket: str) -> None:
        agent = PriorityAgent(llm)
        result = agent.analyze(billing_ticket)
        assert result["output"]["priority"] == "High"

    def test_has_name(self, llm: GeminiService) -> None:
        agent = PriorityAgent(llm)
        assert agent.name == "Priority Agent"


class TestCategoryAgent:
    def test_billing_category(self, llm: GeminiService, billing_ticket: str) -> None:
        agent = CategoryAgent(llm)
        result = agent.analyze(billing_ticket)
        assert result["output"]["category"] == "Billing"

    def test_has_name(self, llm: GeminiService) -> None:
        agent = CategoryAgent(llm)
        assert agent.name == "Category Agent"


class TestResolutionAgent:
    def test_payments_team(self, llm: GeminiService, billing_ticket: str) -> None:
        agent = ResolutionAgent(llm)
        result = agent.analyze(billing_ticket)
        assert result["output"]["recommended_team"] == "Payments Team"

    def test_has_name(self, llm: GeminiService) -> None:
        agent = ResolutionAgent(llm)
        assert agent.name == "Resolution Agent"
