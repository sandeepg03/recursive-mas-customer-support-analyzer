"""Pydantic models for the RecursiveMAS Customer Support Ticket Analyzer."""

from pydantic import BaseModel, Field
from typing import Optional


class TicketInput(BaseModel):
    """Input model for a customer support ticket."""
    ticket: str = Field(..., description="The customer support ticket text to analyze")


class SentimentOutput(BaseModel):
    """Output from the Sentiment Agent."""
    sentiment: str = Field(..., description="Detected sentiment: Positive, Negative, or Neutral")


class PriorityOutput(BaseModel):
    """Output from the Priority Agent."""
    priority: str = Field(..., description="Priority level: Low, Medium, High, or Critical")


class CategoryOutput(BaseModel):
    """Output from the Category Agent."""
    category: str = Field(..., description="Ticket category such as Billing, Technical, Shipping, etc.")


class ResolutionOutput(BaseModel):
    """Output from the Resolution Agent."""
    recommended_team: str = Field(..., description="Team recommended to handle this ticket")


class AnalysisResult(BaseModel):
    """Combined analysis result from all agents."""
    category: str
    priority: str
    sentiment: str
    recommended_team: str
    summary: str = Field(default="", description="Brief summary of the ticket analysis")


class MetricsData(BaseModel):
    """Metrics collected during workflow execution."""
    tokens: int = Field(default=0, description="Total tokens used")
    calls: int = Field(default=0, description="Total LLM calls made")
    time: float = Field(default=0.0, description="Total execution time in seconds")
    communication_flow: list[str] = Field(default_factory=list, description="Ordered list of communication steps")
    max_context_size: int = Field(default=0, description="Maximum context size passed to any single agent")
    estimated: bool = Field(default=False, description="Whether token counts are estimated")


class WorkflowResult(BaseModel):
    """Result from a single workflow run."""
    result: AnalysisResult
    metrics: MetricsData


class ComparisonResponse(BaseModel):
    """Full comparison response from the API."""
    traditional: WorkflowResult
    recursive: WorkflowResult
