# PromptIQ – AI Prompt Evaluation & Improvement Platform

PromptIQ is a modern, responsive web application that helps users evaluate, understand, and improve their AI prompts before using them in AI tools. Designed for students, beginners, developers, content creators, and general AI users.

---

## Non-Negotiable Core Principles
1. **Transparent, Deterministic Scoring:** The same prompt + category always produces the exact same score. No random variations, no fake results.
2. **Honesty:** Scores are heuristic estimates of prompt *structure*, not measurements of AI output quality. Always explicitly stated in the UI.
3. **100% Free & Works Offline:** Zero paid APIs. Fully operational without cloud dependencies. Local AI (Ollama) is optional.
4. **Intent Preservation:** Improvements never remove, contradict, or replace user intent, and never invent facts, names, or numbers. Missing information is placed in `[UPPERCASE_BRACKETS]`.

---

## Technology Stack

- **Frontend:** React 18, Vite, Tailwind CSS 3, React Router v6, Lucide React
- **Backend:** Python 3.10+, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2, SQLite
- **Evaluation Engine:** Pure-Python rule engine with regex matching and NLP tokenization
- **Diff Engine:** Python `difflib.SequenceMatcher` (word level)
- **Local AI (Optional):** Ollama HTTP API (`http://localhost:11434`), default model `llama3.2:3b`
- **Database:** SQLite (`backend/promptiq.db`)
- **Testing:** `pytest` + FastAPI `TestClient` (backend); `vitest` + React Testing Library (frontend)

---

## Prerequisites

- **Python:** 3.10 or higher (tested on Python 3.13)
- **Node.js:** v18 or higher (tested on Node v22)
- **npm:** v9 or higher

---

## Quickstart Setup

### 1. Backend Setup

```bash
# Navigate to the backend directory
cd backend

# (Optional) Create and activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# (Optional) SpaCy English model if desired
# python -m spacy download en_core_web_sm

# Start the backend server on port 8000
uvicorn app.main:app --reload --port 8000
```

The backend API will be available at `http://localhost:8000`.

### 2. Frontend Setup

In a new terminal window:

```bash
# Navigate to the frontend directory
cd frontend

# Install dependencies
npm install

# Start the Vite development server (proxies /api to http://localhost:8000)
npm run dev
```

Open your browser at `http://localhost:5173`.

### 3. Optional Local AI (Ollama) Setup

If you wish to use local LLM-assisted prompt improvements:

```bash
# Install Ollama from https://ollama.ai and pull the default model:
ollama pull llama3.2:3b
```

Once running on port 11434, the frontend automatically detects Ollama and enables the "Use local AI" toggle. If Ollama is unreachable or times out, PromptIQ automatically falls back to the deterministic rule-based engine.

---

## Environment Variables

### Backend (`backend/.env` or system environment):

| Variable | Default | Description |
|---|---|---|
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `8000` | Server port |
| `DATABASE_URL` | `sqlite:///./promptiq.db` | SQLAlchemy SQLite database path |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Allowed frontend CORS origins |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama HTTP endpoint |
| `OLLAMA_MODEL` | `llama3.2:3b` | Default Ollama model name |
| `OLLAMA_TIMEOUT_SECONDS` | `30` | Timeout before falling back to rule engine |

---

## Running Automated Tests

### Backend Tests
```bash
# From workspace root:
python -m pytest -c backend/pytest.ini -v

# Or from within backend/:
cd backend
pytest -v
```
Runs 23 automated tests covering:
- Rubric calibration benchmarks (#1 through #10)
- Determinism verification (10 consecutive iterations)
- Arithmetic scoring precision
- Conflict detection rules
- Rule-based improvement & intent preservation
- Ollama availability check and fallback handling
- API input validation (empty string, 5001 characters, unknown fields)
- History CRUD operations & 404 responses

### Frontend Tests
```bash
cd frontend
npm test
```
Runs Vitest unit tests verifying:
- `ScoreGauge` rendering and delta calculation
- `ParameterBar` visual scores
- `PromptEditor` character limits (5000 chars) and evaluation shortcuts
- `DiffView` additions/removals highlighting and placeholder lists
- `CopyButton` clipboard actions

---

## API Overview

Base URL: `http://localhost:8000`

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/evaluate` | Evaluates prompt across 5 dimensions, saves history row |
| `POST` | `/api/improve` | Rewrites prompt, performs word-level diff, updates history row |
| `GET` | `/api/history` | Lists evaluation records (`limit` default 50, `offset` default 0) |
| `DELETE` | `/api/history/{id}` | Deletes an evaluation record (returns 404 if not found) |
| `GET` | `/api/health` | Returns backend status and Ollama availability |

### Unified Error Response Shape
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Prompt must be between 1 and 5000 characters.",
    "details": [
      {
        "field": "prompt",
        "issue": "too_long"
      }
    ]
  }
}
```

---

## Scoring Methodology Summary

PromptIQ evaluates prompts across five weighted parameters:

1. **Clarity (25%):** Clear imperative verbs, focused instructions, complete sentences, lack of vague filler words, and penalty for dangling pronouns or detected conflicts.
2. **Specificity (20%):** Prompt depth, concrete specifics (digits, technical terms, entities), target audience specification, scope/depth indicators, references/examples, and category-tailored criteria.
3. **Context (20%):** Defined persona/role, situational background, clear purpose/goal, target platform or use case, and provided reference input material.
4. **Constraints (15%):** Length/size limits, tone/style descriptors, explicit inclusion requirements, negative constraints/exclusions, and technical constraints.
5. **Output Format (20%):** Explicit response format (tables, JSON, bullets), structural sections, output quantities, and sequence templates.

**Overall Score:** `round_half_up(Σ score_i × weight_i)` clamped between 0 and 100.
Qualitative labels: 0–29 Weak · 30–49 Needs Work · 50–69 Fair · 70–84 Good · 85–100 Excellent.

---

## Known Limitations

- **Heuristic Estimate:** Scores measure prompt structural completeness according to transparent heuristic rules, not the creative or factual quality of a generative AI output.
- **English Focus:** The rule engine is calibrated for English syntax and vocabulary. Prompts with non-English phrasing receive an advisory notice.
- **Extensible Defaults:** Category roles and formatting guidelines represent general best practices; users are encouraged to adjust `[PLACEHOLDERS]` to suit their specific requirements.
