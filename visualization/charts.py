"""Plotly chart generation for metrics comparison."""

import logging
from typing import Any

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from models.schemas import MetricsData

logger = logging.getLogger(__name__)

# Color palette
COLOR_TRADITIONAL = "#EF553B"  # Coral red
COLOR_RECURSIVE = "#636EFA"    # Royal blue
COLOR_BG = "rgba(0,0,0,0)"
COLOR_GRID = "rgba(128,128,128,0.2)"


def create_token_comparison_chart(
    traditional_metrics: MetricsData,
    recursive_metrics: MetricsData,
) -> go.Figure:
    """Create a bar chart comparing token usage.

    Args:
        traditional_metrics: Metrics from traditional workflow.
        recursive_metrics: Metrics from recursive workflow.

    Returns:
        Plotly Figure object.
    """
    categories = ["Traditional MAS", "RecursiveMAS"]
    tokens = [traditional_metrics.tokens, recursive_metrics.tokens]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[categories[0]],
        y=[tokens[0]],
        name="Traditional MAS",
        marker_color=COLOR_TRADITIONAL,
        text=[f"{tokens[0]:,}"],
        textposition="outside",
        width=0.4,
    ))
    fig.add_trace(go.Bar(
        x=[categories[1]],
        y=[tokens[1]],
        name="RecursiveMAS",
        marker_color=COLOR_RECURSIVE,
        text=[f"{tokens[1]:,}"],
        textposition="outside",
        width=0.4,
    ))

    # Calculate reduction percentage
    if traditional_metrics.tokens > 0:
        reduction = ((traditional_metrics.tokens - recursive_metrics.tokens) / traditional_metrics.tokens) * 100
        title_text = f"Token Usage Comparison ({reduction:.1f}% reduction)"
    else:
        title_text = "Token Usage Comparison"

    fig.update_layout(
        title=dict(text=title_text, font=dict(size=18)),
        yaxis_title="Total Tokens",
        plot_bgcolor=COLOR_BG,
        paper_bgcolor=COLOR_BG,
        yaxis=dict(gridcolor=COLOR_GRID),
        showlegend=False,
        height=400,
        margin=dict(t=60, b=40, l=60, r=20),
    )

    estimated_note = ""
    if traditional_metrics.estimated or recursive_metrics.estimated:
        estimated_note = " (estimated)"
    fig.update_layout(
        annotations=[
            dict(
                text=f"Token counts{estimated_note}",
                xref="paper", yref="paper",
                x=1, y=-0.08,
                showarrow=False,
                font=dict(size=10, color="gray"),
            )
        ]
    )

    return fig


def create_time_comparison_chart(
    traditional_metrics: MetricsData,
    recursive_metrics: MetricsData,
) -> go.Figure:
    """Create a bar chart comparing execution time.

    Args:
        traditional_metrics: Metrics from traditional workflow.
        recursive_metrics: Metrics from recursive workflow.

    Returns:
        Plotly Figure object.
    """
    categories = ["Traditional MAS", "RecursiveMAS"]
    times = [traditional_metrics.time, recursive_metrics.time]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[categories[0]],
        y=[times[0]],
        name="Traditional MAS",
        marker_color=COLOR_TRADITIONAL,
        text=[f"{times[0]:.2f}s"],
        textposition="outside",
        width=0.4,
    ))
    fig.add_trace(go.Bar(
        x=[categories[1]],
        y=[times[1]],
        name="RecursiveMAS",
        marker_color=COLOR_RECURSIVE,
        text=[f"{times[1]:.2f}s"],
        textposition="outside",
        width=0.4,
    ))

    if traditional_metrics.time > 0:
        diff = ((traditional_metrics.time - recursive_metrics.time) / traditional_metrics.time) * 100
        title_text = f"Execution Time Comparison ({diff:.1f}% {'faster' if diff > 0 else 'slower'})"
    else:
        title_text = "Execution Time Comparison"

    fig.update_layout(
        title=dict(text=title_text, font=dict(size=18)),
        yaxis_title="Time (seconds)",
        plot_bgcolor=COLOR_BG,
        paper_bgcolor=COLOR_BG,
        yaxis=dict(gridcolor=COLOR_GRID),
        showlegend=False,
        height=400,
        margin=dict(t=60, b=40, l=60, r=20),
    )

    return fig


def create_calls_comparison_chart(
    traditional_metrics: MetricsData,
    recursive_metrics: MetricsData,
) -> go.Figure:
    """Create a bar chart comparing LLM call counts.

    Args:
        traditional_metrics: Metrics from traditional workflow.
        recursive_metrics: Metrics from recursive workflow.

    Returns:
        Plotly Figure object.
    """
    categories = ["Traditional MAS", "RecursiveMAS"]
    calls = [traditional_metrics.calls, recursive_metrics.calls]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[categories[0]],
        y=[calls[0]],
        name="Traditional MAS",
        marker_color=COLOR_TRADITIONAL,
        text=[str(calls[0])],
        textposition="outside",
        width=0.4,
    ))
    fig.add_trace(go.Bar(
        x=[categories[1]],
        y=[calls[1]],
        name="RecursiveMAS",
        marker_color=COLOR_RECURSIVE,
        text=[str(calls[1])],
        textposition="outside",
        width=0.4,
    ))

    fig.update_layout(
        title=dict(text="LLM Calls Comparison", font=dict(size=18)),
        yaxis_title="Number of Calls",
        plot_bgcolor=COLOR_BG,
        paper_bgcolor=COLOR_BG,
        yaxis=dict(gridcolor=COLOR_GRID, dtick=1),
        showlegend=False,
        height=400,
        margin=dict(t=60, b=40, l=60, r=20),
    )

    return fig


def create_context_comparison_chart(
    traditional_metrics: MetricsData,
    recursive_metrics: MetricsData,
) -> go.Figure:
    """Create a bar chart comparing max context sizes.

    Args:
        traditional_metrics: Metrics from traditional workflow.
        recursive_metrics: Metrics from recursive workflow.

    Returns:
        Plotly Figure object.
    """
    categories = ["Traditional MAS", "RecursiveMAS"]
    sizes = [traditional_metrics.max_context_size, recursive_metrics.max_context_size]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[categories[0]],
        y=[sizes[0]],
        name="Traditional MAS",
        marker_color=COLOR_TRADITIONAL,
        text=[f"{sizes[0]:,}"],
        textposition="outside",
        width=0.4,
    ))
    fig.add_trace(go.Bar(
        x=[categories[1]],
        y=[sizes[1]],
        name="RecursiveMAS",
        marker_color=COLOR_RECURSIVE,
        text=[f"{sizes[1]:,}"],
        textposition="outside",
        width=0.4,
    ))

    if traditional_metrics.max_context_size > 0:
        reduction = (
            (traditional_metrics.max_context_size - recursive_metrics.max_context_size)
            / traditional_metrics.max_context_size
        ) * 100
        title_text = f"Max Context Size ({reduction:.1f}% reduction)"
    else:
        title_text = "Max Context Size Comparison"

    fig.update_layout(
        title=dict(text=title_text, font=dict(size=18)),
        yaxis_title="Context Size (chars)",
        plot_bgcolor=COLOR_BG,
        paper_bgcolor=COLOR_BG,
        yaxis=dict(gridcolor=COLOR_GRID),
        showlegend=False,
        height=400,
        margin=dict(t=60, b=40, l=60, r=20),
    )

    return fig


def create_summary_dashboard(
    traditional_metrics: MetricsData,
    recursive_metrics: MetricsData,
) -> go.Figure:
    """Create a combined dashboard with all comparison metrics.

    Args:
        traditional_metrics: Metrics from traditional workflow.
        recursive_metrics: Metrics from recursive workflow.

    Returns:
        Plotly Figure with subplots.
    """
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            "Token Usage", "Execution Time",
            "LLM Calls", "Max Context Size",
        ),
        vertical_spacing=0.15,
        horizontal_spacing=0.12,
    )

    # Token usage
    fig.add_trace(go.Bar(x=["Traditional"], y=[traditional_metrics.tokens],
                         marker_color=COLOR_TRADITIONAL, name="Traditional",
                         showlegend=True, text=[f"{traditional_metrics.tokens:,}"],
                         textposition="outside"), row=1, col=1)
    fig.add_trace(go.Bar(x=["Recursive"], y=[recursive_metrics.tokens],
                         marker_color=COLOR_RECURSIVE, name="Recursive",
                         showlegend=True, text=[f"{recursive_metrics.tokens:,}"],
                         textposition="outside"), row=1, col=1)

    # Execution time
    fig.add_trace(go.Bar(x=["Traditional"], y=[traditional_metrics.time],
                         marker_color=COLOR_TRADITIONAL, showlegend=False,
                         text=[f"{traditional_metrics.time:.2f}s"],
                         textposition="outside"), row=1, col=2)
    fig.add_trace(go.Bar(x=["Recursive"], y=[recursive_metrics.time],
                         marker_color=COLOR_RECURSIVE, showlegend=False,
                         text=[f"{recursive_metrics.time:.2f}s"],
                         textposition="outside"), row=1, col=2)

    # LLM calls
    fig.add_trace(go.Bar(x=["Traditional"], y=[traditional_metrics.calls],
                         marker_color=COLOR_TRADITIONAL, showlegend=False,
                         text=[str(traditional_metrics.calls)],
                         textposition="outside"), row=2, col=1)
    fig.add_trace(go.Bar(x=["Recursive"], y=[recursive_metrics.calls],
                         marker_color=COLOR_RECURSIVE, showlegend=False,
                         text=[str(recursive_metrics.calls)],
                         textposition="outside"), row=2, col=1)

    # Max context size
    fig.add_trace(go.Bar(x=["Traditional"], y=[traditional_metrics.max_context_size],
                         marker_color=COLOR_TRADITIONAL, showlegend=False,
                         text=[f"{traditional_metrics.max_context_size:,}"],
                         textposition="outside"), row=2, col=2)
    fig.add_trace(go.Bar(x=["Recursive"], y=[recursive_metrics.max_context_size],
                         marker_color=COLOR_RECURSIVE, showlegend=False,
                         text=[f"{recursive_metrics.max_context_size:,}"],
                         textposition="outside"), row=2, col=2)

    fig.update_layout(
        title=dict(text="\U0001f4ca Metrics Comparison Dashboard", font=dict(size=22)),
        height=700,
        plot_bgcolor=COLOR_BG,
        paper_bgcolor=COLOR_BG,
        margin=dict(t=80, b=40, l=60, r=20),
    )
    fig.update_yaxes(gridcolor=COLOR_GRID)

    return fig
