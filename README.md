# RecursiveMAS Customer Support Ticket Analyzer

A production-style Proof-of-Concept comparing **Traditional Multi-Agent Systems (MAS)** with **RecursiveMAS** (hierarchical communication) for customer support ticket analysis.

## Objective

Demonstrate that RecursiveMAS reduces redundant context passing while maintaining equivalent output quality by comparing both architectures on the same ticket analysis task.

## Architecture

### Traditional MAS
```
Ticket → Sentiment → Priority → Category → Resolution
```
Each agent receives the original ticket **plus all previous agent outputs**, creating growing context.

### RecursiveMAS
```
Root
├── Customer Coordinator
│   ├── Sentiment Agent (receives ticket only)
│   └── Priority Agent (receives ticket only)
└── Business Coordinator
    ├── Category Agent (receives ticket only)
    └── Resolution Agent (receives ticket + category)
```
Leaf agents receive **only what they need**. Coordinators aggregate child outputs. Root merges the final result.

## Tech Stack

- **Python 3.12** — Runtime
- **FastAPI** — REST API
- **Streamlit** — Interactive Dashboard
- **Google Gemini API** — LLM Backend
- **Pandas** — Data handling
- **Plotly** — Interactive charts
- **Graphviz** — Communication flow diagrams
- **Pydantic** — Data validation

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variable
```bash
export GEMINI_API_KEY="your-api-key-here"
```
On Windows:
```powershell
$env:GEMINI_API_KEY="your-api-key-here"
```

### 3. Run the API
```bash
uvicorn main:app --reload --port 8000
```
API docs available at: `http://localhost:8000/docs`

### 4. Run the Dashboard
```bash
streamlit run streamlit_app.py
```
Dashboard available at: `http://localhost:8501`

## API Usage

### POST /analyze

**Request:**
```json
{
  "ticket": "Payment deducted twice but order not confirmed. Support team is not responding. Please resolve urgently."
}
```

**Response:**
```json
{
  "traditional": {
    "result": {
      "category": "Billing",
      "priority": "High",
      "sentiment": "Negative",
      "recommended_team": "Payments Team",
      "summary": "Customer reports duplicate payment and delayed support response."
    },
    "metrics": {
      "tokens": 1250,
      "calls": 4,
      "time": 5.32,
      "communication_flow": ["Ticket → Sentiment Agent", "Sentiment → Priority Agent", "Priority → Category Agent", "Category → Resolution Agent"],
      "max_context_size": 480,
      "estimated": false
    }
  },
  "recursive": {
    "result": {
      "category": "Billing",
      "priority": "High",
      "sentiment": "Negative",
      "recommended_team": "Payments Team",
      "summary": "Customer reports duplicate payment and delayed support response."
    },
    "metrics": {
      "tokens": 850,
      "calls": 4,
      "time": 3.15,
      "communication_flow": ["Root → Customer Coordinator", "Customer Coordinator → Sentiment Agent", "Customer Coordinator → Priority Agent", "Root → Business Coordinator", "Business Coordinator → Category Agent", "Business Coordinator → Resolution Agent"],
      "max_context_size": 180,
      "estimated": false
    }
  }
}
```

## Metrics Tracked

| Metric | Description |
|--------|-------------|
| `tokens` | Total tokens consumed across all LLM calls |
| `calls` | Number of LLM invocations |
| `time` | Wall-clock execution time (seconds) |
| `communication_flow` | Ordered sequence of agent communication |
| `max_context_size` | Largest context passed to any single agent |
| `estimated` | Whether token counts are estimated or from API metadata |

## Deployment

This project includes a `render.yaml` for deployment on [Render](https://render.com). Set `GEMINI_API_KEY` as an environment variable in your Render dashboard.

## License

MIT
