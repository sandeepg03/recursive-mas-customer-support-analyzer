"""Unit tests for GeminiService mock responses."""

import os
import pytest
from llm.gemini_service import GeminiService


# Ensure mock mode by unsetting API key
@pytest.fixture(autouse=True)
def unset_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


class TestGeminiServiceMock:
    def test_init_without_key(self) -> None:
        service = GeminiService()
        assert service._initialized is False

    def test_sentiment_negative(self) -> None:
        service = GeminiService()
        result = service.generate(
            prompt="You are a sentiment analysis specialist",
            context="I am frustrated and angry about this issue",
        )
        assert result["response"]["sentiment"] == "Negative"
        assert result["estimated"] is True
        assert result["tokens_used"] > 0

    def test_sentiment_positive(self) -> None:
        service = GeminiService()
        result = service.generate(
            prompt="You are a sentiment analysis specialist",
            context="Thank you so much, great service!",
        )
        assert result["response"]["sentiment"] == "Positive"

    def test_priority_high(self) -> None:
        service = GeminiService()
        result = service.generate(
            prompt="You are a priority classification specialist",
            context="This is urgent, payment deducted twice",
        )
        assert result["response"]["priority"] == "High"

    def test_category_billing(self) -> None:
        service = GeminiService()
        result = service.generate(
            prompt="You are a category classification specialist",
            context="Payment was deducted but no refund received",
        )
        assert result["response"]["category"] == "Billing"

    def test_category_shipping(self) -> None:
        service = GeminiService()
        result = service.generate(
            prompt="You are a category classification specialist",
            context="My package delivery is delayed",
        )
        assert result["response"]["category"] == "Shipping"

    def test_resolution_payments(self) -> None:
        service = GeminiService()
        result = service.generate(
            prompt="You are a resolution specialist",
            context="Billing issue with payment deducted",
        )
        assert result["response"]["recommended_team"] == "Payments Team"

    def test_summary(self) -> None:
        service = GeminiService()
        result = service.generate(
            prompt="Write a brief summary",
            context="Some ticket analysis",
        )
        assert "summary" in result["response"]

    def test_input_length_tracked(self) -> None:
        service = GeminiService()
        result = service.generate(prompt="You are a sentiment analysis specialist", context="test")
        assert result["input_length"] > 0

    def test_max_retries_default(self) -> None:
        service = GeminiService()
        assert service.max_retries == 3

    def test_temperature_default(self) -> None:
        service = GeminiService()
        assert service.temperature == 0.0
