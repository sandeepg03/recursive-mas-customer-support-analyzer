"""Communication flow diagrams using Graphviz with text fallback."""

import logging
import os
import tempfile
from typing import Optional

logger = logging.getLogger(__name__)


def _check_graphviz_available() -> bool:
    """Check if Graphviz is available for rendering."""
    try:
        import graphviz
        # Try to find the Graphviz executable
        dot = graphviz.Source("digraph { a -> b }")
        dot.pipe(format="svg")
        return True
    except Exception:
        return False


def create_traditional_diagram() -> dict[str, Optional[str]]:
    """Create a diagram for the Traditional MAS communication flow.

    Returns:
        Dictionary with 'svg' (SVG string or None) and 'text' (text fallback).
    """
    text_diagram = (
        "\u250c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2510\n"
        "\u2502  Customer       \u2502\n"
        "\u2502  Ticket          \u2502\n"
        "\u2514\u2500\u2500\u2500\u2500\u2500\u252c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2518\n"
        "      \u2502\n"
        "      \u25bc\n"
        "\u250c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2510\n"
        "\u2502 Sentiment Agent  \u2502 \u2500\u2500 receives: ticket\n"
        "\u2514\u2500\u2500\u2500\u2500\u2500\u252c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2518\n"
        "      \u2502 ticket + sentiment\n"
        "      \u25bc\n"
        "\u250c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2510\n"
        "\u2502 Priority Agent   \u2502 \u2500\u2500 receives: ticket + sentiment\n"
        "\u2514\u2500\u2500\u2500\u2500\u2500\u252c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2518\n"
        "      \u2502 ticket + sentiment + priority\n"
        "      \u25bc\n"
        "\u250c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2510\n"
        "\u2502 Category Agent   \u2502 \u2500\u2500 receives: ticket + sentiment + priority\n"
        "\u2514\u2500\u2500\u2500\u2500\u2500\u252c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2518\n"
        "      \u2502 ticket + ALL previous outputs\n"
        "      \u25bc\n"
        "\u250c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2510\n"
        "\u2502 Resolution Agent \u2502 \u2500\u2500 receives: ticket + ALL previous outputs\n"
        "\u2514\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2518\n"
        "\n"
        "\u26a0\ufe0f  Context grows at each step (redundant passing)"
    )

    svg = None
    try:
        if _check_graphviz_available():
            import graphviz
            dot = graphviz.Digraph("Traditional MAS", format="svg")
            dot.attr(rankdir="TB", bgcolor="transparent")
            dot.attr("node", shape="box", style="rounded,filled", fillcolor="#FFEBEE",
                     fontname="Helvetica", fontsize="11")
            dot.attr("edge", fontname="Helvetica", fontsize="9", color="#555555")

            dot.node("ticket", "Customer\nTicket", fillcolor="#E3F2FD")
            dot.node("sentiment", "Sentiment\nAgent")
            dot.node("priority", "Priority\nAgent")
            dot.node("category", "Category\nAgent")
            dot.node("resolution", "Resolution\nAgent")

            dot.edge("ticket", "sentiment", label="ticket")
            dot.edge("sentiment", "priority", label="ticket +\nsentiment")
            dot.edge("priority", "category", label="ticket + sentiment\n+ priority")
            dot.edge("category", "resolution", label="ticket + ALL\nprevious outputs")

            svg = dot.pipe(format="svg").decode("utf-8")
            logger.info("Generated Graphviz SVG for Traditional MAS diagram")
    except Exception as e:
        logger.warning("Graphviz rendering failed, using text fallback: %s", e)

    return {"svg": svg, "text": text_diagram}


def create_recursive_diagram() -> dict[str, Optional[str]]:
    """Create a diagram for the RecursiveMAS communication flow.

    Returns:
        Dictionary with 'svg' (SVG string or None) and 'text' (text fallback).
    """
    text_diagram = (
        "\u250c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2510\n"
        "\u2502      Root Agent       \u2502\n"
        "\u2514\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u252c\u2500\u2500\u2500\u252c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2518\n"
        "          \u2502   \u2502\n"
        "    \u250c\u2500\u2500\u2500\u2500\u2500\u2518   \u2514\u2500\u2500\u2500\u2500\u2500\u2510\n"
        "    \u25bc               \u25bc\n"
        "\u250c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2510  \u250c\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2510\n"
        "\u2502 Customer  \u2502  \u2502 Business  \u2502\n"
        "\u2502 Coord.    \u2502  \u2502 Coord.    \u2502\n"
        "\u2514\u2500\u252c\u2500\u2500\u252c\u2500\u2500\u2500\u2500\u2500\u2518  \u2514\u2500\u252c\u2500\u2500\u252c\u2500\u2500\u2500\u2500\u2500\u2518\n"
        "  \u2502  \u2502          \u2502  \u2502\n"
        "  \u25bc  \u25bc          \u25bc  \u25bc\n"
        "\u250c\u2500\u2500\u2510\u250c\u2500\u2500\u2510    \u250c\u2500\u2500\u2510\u250c\u2500\u2500\u2500\u2500\u2510\n"
        "\u2502S \u2502\u2502P \u2502    \u2502C \u2502\u2502R   \u2502\n"
        "\u2514\u2500\u2500\u2518\u2514\u2500\u2500\u2518    \u2514\u2500\u2500\u2518\u2514\u2500\u2500\u2500\u2500\u2518\n"
        "\n"
        "S = Sentiment Agent (ticket only)\n"
        "P = Priority Agent  (ticket only)\n"
        "C = Category Agent  (ticket only)\n"
        "R = Resolution Agent (ticket + category)\n"
        "\n"
        "\u2705 Minimal context passing \u2014 no redundancy"
    )

    svg = None
    try:
        if _check_graphviz_available():
            import graphviz
            dot = graphviz.Digraph("RecursiveMAS", format="svg")
            dot.attr(rankdir="TB", bgcolor="transparent")
            dot.attr("node", shape="box", style="rounded,filled",
                     fontname="Helvetica", fontsize="11")
            dot.attr("edge", fontname="Helvetica", fontsize="9", color="#555555")

            dot.node("root", "Root\nAgent", fillcolor="#E8EAF6")
            dot.node("customer", "Customer\nCoordinator", fillcolor="#E3F2FD")
            dot.node("business", "Business\nCoordinator", fillcolor="#E3F2FD")
            dot.node("sentiment", "Sentiment\nAgent", fillcolor="#E8F5E9")
            dot.node("priority", "Priority\nAgent", fillcolor="#E8F5E9")
            dot.node("category", "Category\nAgent", fillcolor="#FFF3E0")
            dot.node("resolution", "Resolution\nAgent", fillcolor="#FFF3E0")

            dot.edge("root", "customer", label="ticket")
            dot.edge("root", "business", label="ticket")
            dot.edge("customer", "sentiment", label="ticket only")
            dot.edge("customer", "priority", label="ticket only")
            dot.edge("business", "category", label="ticket only")
            dot.edge("business", "resolution", label="ticket +\ncategory")

            svg = dot.pipe(format="svg").decode("utf-8")
            logger.info("Generated Graphviz SVG for RecursiveMAS diagram")
    except Exception as e:
        logger.warning("Graphviz rendering failed, using text fallback: %s", e)

    return {"svg": svg, "text": text_diagram}


def render_diagram(diagram_data: dict[str, Optional[str]], use_svg: bool = True) -> str:
    """Render a diagram as either SVG or text.

    Args:
        diagram_data: Dictionary from create_*_diagram functions.
        use_svg: Whether to prefer SVG rendering.

    Returns:
        SVG string or text diagram.
    """
    if use_svg and diagram_data.get("svg"):
        return diagram_data["svg"]
    return diagram_data.get("text", "Diagram unavailable")
