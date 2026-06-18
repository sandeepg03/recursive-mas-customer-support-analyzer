# Architecture — RecursiveMAS Customer Support Ticket Analyzer

## Overview

This project implements and compares two Multi-Agent System (MAS) architectures for analyzing customer support tickets. The goal is to demonstrate that a **hierarchical (recursive)** MAS reduces redundant context passing while maintaining equivalent output quality compared to a **traditional (sequential)** MAS.

---

## Architecture Comparison

### Traditional MAS — Sequential Pipeline

```
┌──────────┐     ┌───────────────┐     ┌────────────────┐     ┌────────────────┐     ┌──────────────────┐
│  Ticket  │────▶│ Sentiment     │────▶│ Priority       │────▶│ Category       │────▶│ Resolution       │
│  Input   │     │ Agent         │     │ Agent          │     │ Agent          │     │ Agent            │
└──────────┘     └───────────────┘     └────────────────┘     └────────────────┘     └──────────────────┘
                  receives:             receives:              receives:              receives:
                  • ticket              • ticket               • ticket               • ticket
                                        • sentiment output     • sentiment output     • sentiment output
                                                               • priority output      • priority output
                                                                                      • category output
```

**Problem:** Each agent receives the original ticket **plus ALL previous agent outputs**. The context grows linearly with each step, leading to:
- Increased token consumption
- Larger prompt sizes (higher latency and cost)
- Redundant information passed to agents that don't need it

### RecursiveMAS — Hierarchical Delegation

```
                            ┌──────────┐
                            │   Root   │
                            │  Agent   │
                            └────┬─────┘
                     ┌───────────┴───────────┐
                     ▼                       ▼
            ┌────────────────┐      ┌────────────────┐
            │   Customer     │      │   Business     │
            │  Coordinator   │      │  Coordinator   │
            └───────┬────────┘      └───────┬────────┘
               ┌────┴────┐            ┌────┴────┐
               ▼         ▼            ▼         ▼
         ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
         │Sentiment │ │Priority  │ │Category  │ │Resolution│
         │ Agent    │ │ Agent    │ │ Agent    │ │ Agent    │
         └──────────┘ └──────────┘ └──────────┘ └──────────┘
          ticket only  ticket only  ticket only  ticket +
                                                 category
```

**Solution:** Each leaf agent receives **only what it needs**:
- Sentiment Agent → ticket only
- Priority Agent → ticket only
- Category Agent → ticket only
- Resolution Agent → ticket + category (needs category to route to correct team)

Coordinators aggregate their children's outputs. Root merges the final result.

---

## Component Architecture

```
recursive_mas_project/
│
├── models/
│   └── schemas.py          # Pydantic data models (shared contract)
│
├── llm/
│   └── gemini_service.py   # Google Gemini API wrapper with retry + mock
│
├── agents/                 # Individual analysis agents
│   ├── sentiment_agent.py  # Detects ticket sentiment
│   ├── priority_agent.py   # Classifies urgency level
│   ├── category_agent.py   # Identifies ticket category
│   └── resolution_agent.py # Recommends handling team
│
├── traditional/
│   └── traditional_workflow.py   # Sequential pipeline orchestration
│
├── recursive/
│   ├── root_agent.py             # Root orchestrator
│   ├── customer_coordinator.py   # Aggregates Sentiment + Priority
│   └── business_coordinator.py   # Aggregates Category + Resolution
│
├── metrics/
│   ├── timer.py            # Performance timing utility
│   └── metrics_tracker.py  # Token, call, flow, and context tracking
│
├── api/
│   └── routes.py           # FastAPI endpoint: POST /analyze
│
├── visualization/
│   ├── charts.py           # Plotly comparison charts
│   └── diagrams.py         # Graphviz flow diagrams
│
├── main.py                 # FastAPI application entry point
├── streamlit_app.py        # Streamlit dashboard
├── requirements.txt        # Python dependencies
├── render.yaml             # Render.com deployment config
└── tests/                  # Test suite (pytest)
```

---

## Data Flow

### Request Lifecycle

```
User Input (Streamlit / API)
        │
        ▼
  POST /analyze  ←── TicketInput { ticket: string }
        │
        ├──▶ TraditionalWorkflow.run(ticket) ──▶ WorkflowResult
        │
        └──▶ RecursiveWorkflow.run(ticket)   ──▶ WorkflowResult
        │
        ▼
  ComparisonResponse { traditional, recursive }
        │
        ▼
  Dashboard renders: results + metrics + charts + diagrams
```

### Metrics Tracked

| Metric | What It Measures | Why It Matters |
|--------|-----------------|----------------|
| `tokens` | Total tokens across all LLM calls | Cost efficiency |
| `calls` | Number of LLM invocations | API usage |
| `time` | Wall-clock execution time | User experience |
| `max_context_size` | Largest prompt sent to any agent | Context efficiency (key hypothesis metric) |
| `communication_flow` | Ordered agent communication steps | Architecture visibility |
| `estimated` | Whether token counts are from API or estimated | Data quality indicator |

---

## LLM Integration

### Gemini Service Design

```
GeminiService
  ├── generate(prompt, context)
  │     ├── Live Mode:  Google Gemini API (temperature=0, JSON mode)
  │     │     ├── Attempt 1 → parse JSON response
  │     │     ├── Attempt 2 → retry with backoff (2s)
  │     │     └── Attempt 3 → retry with backoff (4s)
  │     │           └── All failed → fallback to mock
  │     │
  │     └── Mock Mode:  keyword-based deterministic responses
  │           ├── "sentiment analysis specialist" → sentiment detection
  │           ├── "priority classification specialist" → urgency classification
  │           ├── "category classification specialist" → ticket categorization
  │           └── "resolution specialist" → team recommendation
  │
  └── Token Tracking
        ├── Primary: API usage_metadata (total_token_count)
        └── Fallback: character-based estimation (chars / 4)
```

---

## Key Design Decisions

1. **Agent prompts use unique identifiers** (e.g., "sentiment analysis specialist") — enables precise mock routing without keyword collisions when previous outputs contain agent type names.

2. **Resolution Agent gets category context** in RecursiveMAS — because team routing logically depends on the ticket category. This is an intentional minimal dependency, not context leaking.

3. **Root → Coordinator flows tracked via `add_communication()`** — these are non-LLM hierarchical dispatches (no tokens consumed) distinct from `record_call()` which tracks actual LLM invocations.

4. **Mock fallback is always available** — ensures the project is fully runnable without a Gemini API key, critical for demos and testing.

5. **Temperature = 0** for all LLM calls — ensures deterministic, reproducible outputs for fair comparison between architectures.
