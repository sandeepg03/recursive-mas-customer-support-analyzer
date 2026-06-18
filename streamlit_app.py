"""Streamlit dashboard for the RecursiveMAS Customer Support Ticket Analyzer."""

import logging
import os
import sys

import streamlit as st

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.schemas import MetricsData
from traditional.traditional_workflow import TraditionalWorkflow
from recursive.root_agent import RecursiveWorkflow
from visualization.charts import (
    create_token_comparison_chart,
    create_time_comparison_chart,
    create_calls_comparison_chart,
    create_context_comparison_chart,
)
from visualization.diagrams import create_traditional_diagram, create_recursive_diagram

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# =============================================================================
# Page Configuration
# =============================================================================
st.set_page_config(
    page_title="RecursiveMAS Customer Support Analyzer",
    page_icon="\U0001f916",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =============================================================================
# Custom CSS
# =============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    .stApp {
        font-family: 'Inter', sans-serif;
    }

    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }

    .main-header h1 {
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }

    .main-header p {
        font-size: 1.1rem;
        opacity: 0.9;
    }

    .result-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        border-left: 4px solid;
    }

    .metric-highlight {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
    }

    .traditional-panel {
        border-left-color: #EF553B;
    }

    .recursive-panel {
        border-left-color: #636EFA;
    }

    .flow-step {
        background: rgba(102, 126, 234, 0.1);
        padding: 0.4rem 0.8rem;
        border-radius: 8px;
        margin: 0.2rem 0;
        font-family: monospace;
        font-size: 0.85rem;
    }

    .comparison-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
    }

    .badge-better {
        background: #e8f5e9;
        color: #2e7d32;
    }

    .badge-worse {
        background: #ffebee;
        color: #c62828;
    }

    .stTextArea textarea {
        border-radius: 12px;
        border: 2px solid #e0e0e0;
        font-size: 1rem;
    }

    .stTextArea textarea:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.2);
    }

    div[data-testid="stButton"] > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 1.05rem;
        width: 100%;
        transition: all 0.3s ease;
    }

    div[data-testid="stButton"] > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# Header
# =============================================================================
st.markdown("""
<div class="main-header">
    <h1>\U0001f916 RecursiveMAS Customer Support Analyzer</h1>
    <p>Compare Traditional Multi-Agent Systems vs RecursiveMAS for ticket analysis</p>
</div>
""", unsafe_allow_html=True)

# =============================================================================
# Sidebar
# =============================================================================
with st.sidebar:
    st.markdown("### \u2699\ufe0f Configuration")

    api_key_status = "\u2705 Configured" if os.environ.get("GEMINI_API_KEY") else "\u26a0\ufe0f Not set (mock mode)"
    st.markdown(f"**Gemini API Key:** {api_key_status}")

    st.markdown("---")
    st.markdown("### \U0001f4d6 About")
    st.markdown("""
    This PoC compares two multi-agent architectures:

    **Traditional MAS** \u2014 Sequential pipeline where each
    agent receives all previous outputs.

    **RecursiveMAS** \u2014 Hierarchical structure with
    minimal context passing through coordinators.
    """)

    st.markdown("---")
    st.markdown("### \U0001f3d7\ufe0f Architecture")
    st.markdown("""
    **Traditional:**
    ```
    Ticket \u2192 Sentiment \u2192 Priority
           \u2192 Category \u2192 Resolution
    ```

    **Recursive:**
    ```
    Root
    \u251c\u2500 Customer Coord.
    \u2502  \u251c\u2500 Sentiment
    \u2502  \u2514\u2500 Priority
    \u2514\u2500 Business Coord.
       \u251c\u2500 Category
       \u2514\u2500 Resolution
    ```
    """)

# =============================================================================
# Input Section
# =============================================================================
DEFAULT_TICKET = (
    "Payment deducted twice but order not confirmed. "
    "Support team is not responding. Please resolve urgently."
)

st.markdown("### \U0001f4e9 Enter Support Ticket")
ticket_text = st.text_area(
    "Paste a customer support ticket below:",
    value=DEFAULT_TICKET,
    height=120,
    placeholder="Type or paste a customer support ticket here...",
)

col_btn, col_spacer = st.columns([1, 3])
with col_btn:
    analyze_clicked = st.button("\U0001f50d Analyze Ticket", use_container_width=True)

# =============================================================================
# Analysis Execution
# =============================================================================
if analyze_clicked and ticket_text.strip():
    with st.spinner("\u23f3 Running both workflows... This may take a moment."):
        try:
            # Run Traditional MAS
            traditional_workflow = TraditionalWorkflow()
            traditional_result = traditional_workflow.run(ticket_text.strip())

            # Run RecursiveMAS
            recursive_workflow = RecursiveWorkflow()
            recursive_result = recursive_workflow.run(ticket_text.strip())

            # Store in session state
            st.session_state["traditional"] = traditional_result
            st.session_state["recursive"] = recursive_result
            st.session_state["analyzed"] = True

        except Exception as e:
            st.error(f"\u274c Analysis failed: {str(e)}")
            logger.error("Analysis failed: %s", e, exc_info=True)

elif analyze_clicked and not ticket_text.strip():
    st.warning("\u26a0\ufe0f Please enter a ticket to analyze.")

# =============================================================================
# Results Display
# =============================================================================
if st.session_state.get("analyzed"):
    traditional = st.session_state["traditional"]
    recursive = st.session_state["recursive"]

    st.markdown("---")
    st.markdown("## \U0001f4ca Analysis Results")

    # ----- Two-panel layout -----
    col_trad, col_sep, col_rec = st.columns([1, 0.05, 1])

    with col_trad:
        st.markdown("""
        <div style="text-align:center; padding:0.8rem; background:linear-gradient(135deg, #ff6b6b22, #ee5a2422);
                    border-radius:12px; margin-bottom:1rem;">
            <h3 style="color:#EF553B; margin:0;">\U0001f534 Traditional MAS</h3>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"**Category:** `{traditional.result.category}`")
        st.markdown(f"**Priority:** `{traditional.result.priority}`")
        st.markdown(f"**Sentiment:** `{traditional.result.sentiment}`")
        st.markdown(f"**Recommended Team:** `{traditional.result.recommended_team}`")
        st.markdown(f"**Summary:** {traditional.result.summary}")

        st.markdown("---")
        st.markdown("**\U0001f4c8 Metrics:**")
        mc1, mc2, mc3 = st.columns(3)
        mc1.metric("Tokens", f"{traditional.metrics.tokens:,}")
        mc2.metric("LLM Calls", traditional.metrics.calls)
        mc3.metric("Time", f"{traditional.metrics.time:.2f}s")

        st.metric("Max Context Size", f"{traditional.metrics.max_context_size:,} chars")

        if traditional.metrics.estimated:
            st.caption("\u26a0\ufe0f Token counts are estimated")

        st.markdown("**Communication Flow:**")
        for step in traditional.metrics.communication_flow:
            st.markdown(f'<div class="flow-step">{step}</div>', unsafe_allow_html=True)

    with col_rec:
        st.markdown("""
        <div style="text-align:center; padding:0.8rem; background:linear-gradient(135deg, #636EFA22, #764ba222);
                    border-radius:12px; margin-bottom:1rem;">
            <h3 style="color:#636EFA; margin:0;">\U0001f535 RecursiveMAS</h3>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"**Category:** `{recursive.result.category}`")
        st.markdown(f"**Priority:** `{recursive.result.priority}`")
        st.markdown(f"**Sentiment:** `{recursive.result.sentiment}`")
        st.markdown(f"**Recommended Team:** `{recursive.result.recommended_team}`")
        st.markdown(f"**Summary:** {recursive.result.summary}")

        st.markdown("---")
        st.markdown("**\U0001f4c8 Metrics:**")
        mr1, mr2, mr3 = st.columns(3)

        token_delta = traditional.metrics.tokens - recursive.metrics.tokens
        mr1.metric("Tokens", f"{recursive.metrics.tokens:,}",
                   delta=f"{token_delta:+,}", delta_color="normal")

        call_delta = traditional.metrics.calls - recursive.metrics.calls
        mr2.metric("LLM Calls", recursive.metrics.calls,
                   delta=f"{call_delta:+,}", delta_color="normal")

        time_delta = traditional.metrics.time - recursive.metrics.time
        mr3.metric("Time", f"{recursive.metrics.time:.2f}s",
                   delta=f"{time_delta:+.2f}s", delta_color="normal")

        ctx_delta = traditional.metrics.max_context_size - recursive.metrics.max_context_size
        st.metric("Max Context Size", f"{recursive.metrics.max_context_size:,} chars",
                  delta=f"{ctx_delta:+,} chars", delta_color="normal")

        if recursive.metrics.estimated:
            st.caption("\u26a0\ufe0f Token counts are estimated")

        st.markdown("**Communication Flow:**")
        for step in recursive.metrics.communication_flow:
            st.markdown(f'<div class="flow-step">{step}</div>', unsafe_allow_html=True)

    # =============================================================================
    # Charts Section
    # =============================================================================
    st.markdown("---")
    st.markdown("## \U0001f4ca Comparison Charts")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        token_chart = create_token_comparison_chart(
            traditional.metrics, recursive.metrics
        )
        st.plotly_chart(token_chart, use_container_width=True)

    with chart_col2:
        time_chart = create_time_comparison_chart(
            traditional.metrics, recursive.metrics
        )
        st.plotly_chart(time_chart, use_container_width=True)

    chart_col3, chart_col4 = st.columns(2)

    with chart_col3:
        calls_chart = create_calls_comparison_chart(
            traditional.metrics, recursive.metrics
        )
        st.plotly_chart(calls_chart, use_container_width=True)

    with chart_col4:
        context_chart = create_context_comparison_chart(
            traditional.metrics, recursive.metrics
        )
        st.plotly_chart(context_chart, use_container_width=True)

    # =============================================================================
    # Communication Flow Diagrams
    # =============================================================================
    st.markdown("---")
    st.markdown("## \U0001f310 Communication Flow Diagrams")

    diag_col1, diag_col2 = st.columns(2)

    with diag_col1:
        st.markdown("### Traditional MAS Flow")
        trad_diagram = create_traditional_diagram()
        if trad_diagram["svg"]:
            st.markdown(trad_diagram["svg"], unsafe_allow_html=True)
        else:
            st.code(trad_diagram["text"], language=None)

    with diag_col2:
        st.markdown("### RecursiveMAS Flow")
        rec_diagram = create_recursive_diagram()
        if rec_diagram["svg"]:
            st.markdown(rec_diagram["svg"], unsafe_allow_html=True)
        else:
            st.code(rec_diagram["text"], language=None)

    # =============================================================================
    # Summary Analysis
    # =============================================================================
    st.markdown("---")
    st.markdown("## \U0001f9e0 Key Findings")

    t_metrics = traditional.metrics
    r_metrics = recursive.metrics

    findings = []

    # Token reduction
    if t_metrics.tokens > 0 and r_metrics.tokens < t_metrics.tokens:
        pct = ((t_metrics.tokens - r_metrics.tokens) / t_metrics.tokens) * 100
        findings.append(f"\u2705 **Token Reduction:** RecursiveMAS used **{pct:.1f}% fewer tokens** ({r_metrics.tokens:,} vs {t_metrics.tokens:,})")
    elif t_metrics.tokens > 0:
        findings.append(f"\u26a0\ufe0f Token usage was similar or higher in RecursiveMAS ({r_metrics.tokens:,} vs {t_metrics.tokens:,})")

    # Context reduction
    if t_metrics.max_context_size > 0 and r_metrics.max_context_size < t_metrics.max_context_size:
        pct = ((t_metrics.max_context_size - r_metrics.max_context_size) / t_metrics.max_context_size) * 100
        findings.append(f"\u2705 **Context Reduction:** RecursiveMAS reduced max context by **{pct:.1f}%** ({r_metrics.max_context_size:,} vs {t_metrics.max_context_size:,} chars)")

    # Time comparison
    if t_metrics.time > 0:
        if r_metrics.time < t_metrics.time:
            pct = ((t_metrics.time - r_metrics.time) / t_metrics.time) * 100
            findings.append(f"\u2705 **Speed:** RecursiveMAS was **{pct:.1f}% faster** ({r_metrics.time:.2f}s vs {t_metrics.time:.2f}s)")
        else:
            pct = ((r_metrics.time - t_metrics.time) / t_metrics.time) * 100
            findings.append(f"\u26a0\ufe0f RecursiveMAS was {pct:.1f}% slower ({r_metrics.time:.2f}s vs {t_metrics.time:.2f}s)")

    # Output quality
    if (traditional.result.category == recursive.result.category
            and traditional.result.priority == recursive.result.priority
            and traditional.result.sentiment == recursive.result.sentiment):
        findings.append("\u2705 **Output Quality:** Both architectures produced **identical** analysis results")
    else:
        diffs = []
        if traditional.result.category != recursive.result.category:
            diffs.append(f"category ({traditional.result.category} vs {recursive.result.category})")
        if traditional.result.priority != recursive.result.priority:
            diffs.append(f"priority ({traditional.result.priority} vs {recursive.result.priority})")
        if traditional.result.sentiment != recursive.result.sentiment:
            diffs.append(f"sentiment ({traditional.result.sentiment} vs {recursive.result.sentiment})")
        findings.append(f"\u26a0\ufe0f **Output Differences:** {', '.join(diffs)}")

    for finding in findings:
        st.markdown(finding)

    # Estimation note
    if t_metrics.estimated or r_metrics.estimated:
        st.markdown("\n---")
        st.caption("\u2139\ufe0f Token counts are estimated from text length when Gemini API metadata is unavailable.")

else:
    # Empty state
    st.markdown("---")
    st.markdown("""
    <div style="text-align:center; padding:3rem; opacity:0.6;">
        <p style="font-size:3rem;">\U0001f4e8</p>
        <p style="font-size:1.2rem;">Enter a support ticket above and click <strong>Analyze</strong> to compare architectures.</p>
    </div>
    """, unsafe_allow_html=True)
