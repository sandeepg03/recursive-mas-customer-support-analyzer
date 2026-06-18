"""Shared test fixtures for the RecursiveMAS test suite."""

import sys
import os
import pytest

# Ensure project root is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


SAMPLE_TICKETS = {
    "billing": "Payment deducted twice but order not confirmed. Support team is not responding. Please resolve urgently.",
    "shipping": "My package has been stuck in transit for 2 weeks. Tracking shows no update since last Monday. Please help locate it.",
    "technical": "App keeps crashing every time I try to log in. I've reinstalled it three times already. Very frustrating experience.",
    "positive": "Just wanted to say thank you for the excellent support yesterday. The agent was very helpful and resolved my issue quickly!",
    "neutral": "I would like to know the return policy for items purchased during the sale. Could you share the details?",
}


@pytest.fixture
def billing_ticket() -> str:
    return SAMPLE_TICKETS["billing"]


@pytest.fixture
def shipping_ticket() -> str:
    return SAMPLE_TICKETS["shipping"]


@pytest.fixture
def technical_ticket() -> str:
    return SAMPLE_TICKETS["technical"]


@pytest.fixture
def positive_ticket() -> str:
    return SAMPLE_TICKETS["positive"]


@pytest.fixture
def neutral_ticket() -> str:
    return SAMPLE_TICKETS["neutral"]
