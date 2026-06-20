# Aletheia

> A multi-agent autonomous research assistant that grounds its answers in arXiv papers, with three response modes tuned for different latency-depth trade-offs.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-1C3C3C)](https://langchain-ai.github.io/langgraph/)
[![Gemini](https://img.shields.io/badge/Gemini-2.5%20Pro-4285F4?logo=google)](https://ai.google.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-Frontend-61DAFB?logo=react&logoColor=white)](https://react.dev/)

*Aletheia (ἀλήθεια) — Greek for **disclosure** or **truth-as-unconcealment**. The name reflects the project's central principle: every claim the system makes should be grounded, citable, and unconcealed from the underlying source.*

---

## What it does

Aletheia takes a research question, plans how to answer it, retrieves relevant arXiv papers, reasons over them, critiques its own draft, and produces a final citation-backed answer. It operates as five cooperating agents in a LangGraph workflow, and it can run in three different modes depending on how much depth versus speed you want.

Built as the capstone for MAQ Software's Agentic AI training program (Jan–Mar 2026), with architecture, implementation, and the three-mode design chosen and built independently.

## Why it exists

LLMs hallucinate when asked about specific research. Off-the-shelf RAG chatbots return one-shot answers that often miss nuance, conflate sources, or confidently misstate findings. Aletheia tackles this by:

1. **Decomposing** the query into sub-questions before retrieving, so the retrieval step is targeted instead of one-shot.
2. **Reflecting** on its own draft answer against the retrieved evidence — catching unsupported claims before they reach the user.
3. **Adapting** the depth of reasoning to the question. Not every query needs a full deep-research pass; a quick factual question shouldn't pay the latency cost of one.

## Architecture

Aletheia is a directed multi-agent graph built on LangGraph. State flows linearly through the agents, with an optional self-critique loop back to the Writer.

```mermaid
flowchart LR
    U[User Query] --> P[Planner]
    P -->|sub-questions| R[Retriever]
    R -->|relevant chunks| RS[Reasoner]
    RS -->|draft + evidence| RF[Reflector]
    RF -->|approved| W[Writer]
    RF -->|critique| RS
    W --> A[Final Answer]
    
    subgraph Knowledge
      DB[(FAISS Index<br/>arXiv embeddings)]
    end
    R <--> DB
```

**The five agents:**

| Agent | Role |
|---|---|
| **Planner** | Decomposes the user's query into focused sub-questions. Decides what retrieval is actually needed. |
| **Retriever** | Pulls relevant paper chunks from the FAISS vector store using sub-question embeddings. |
| **Reasoner** | Synthesizes evidence into a structured draft answer, with inline references to retrieved chunks. |
| **Reflector** | Critiques the draft for unsupported claims, missing context, or weak grounding. Can loop back to the Reasoner. |
| **Writer** | Produces the final, polished, citation-backed answer for the user. |

## The three response modes

Aletheia exposes the depth-vs-latency trade-off as a first-class user choice:

| Mode | Agents Activated | When to Use |
|---|---|---|
| **Fast** | Planner → Retriever → Writer | Quick factual lookups, definitions, single-paper questions. Skips reasoning depth and reflection for speed. |
| **Research** | Planner → Retriever → Reasoner → Writer | Default mode. Full reasoning over retrieved evidence, single-pass. Good balance of depth and latency. |
| **Reflect** | Planner → Retriever → Reasoner → Reflector → Writer (with critique loop) | Deep-research mode. Reasoner produces a draft, Reflector critiques it against evidence, loop until the draft holds up. Highest quality, slowest. |

## Tech stack

- **Orchestration:** LangGraph (stateful agent graph), LangChain
- **LLM:** Google Gemini 2.5 Pro
- **Retrieval:** FAISS (CPU) for dense vector search, Sentence Transformers for embeddings
- **Knowledge source:** arXiv (paper PDFs, parsed and chunked)
- **Backend:** FastAPI (Python)
- **Frontend:** React + Tailwind CSS
- **Language:** Python 3.10+ (backend), JavaScript (frontend)

## Project structure

```
aletheia/
├── agents/              # Individual agent implementations (Planner, Retriever, Reasoner, Reflector, Writer)
├── orchestrator/        # LangGraph state graph + mode routing
├── retriever/           # arXiv ingestion, chunking, FAISS index management
├── api/                 # FastAPI server (chat endpoint, mode selection)
├── aletheia-frontend/   # React chat UI
├── config/              # Settings, prompt templates
├── utils/               # Shared helpers
├── tests/               # Test suite for orchestrator, agents, memory, LLM layer
├── memory_store.json    # Session memory (conversation state)
├── requirements.txt
└── README.md
```

## Getting started

### Prerequisites

- Python 3.10 or higher
- Node.js 18+ (for the React frontend)
- A Google Gemini API key — get one at [aistudio.google.com](https://aistudio.google.com/)

### Backend setup

```bash
# Clone the repo
git clone https://github.com/Akira509/aletheia.git
cd aletheia

# Create a virtual environment
python -m venv venv
source venv/bin/activate         # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

**Example `.env`:**

```env
GEMINI_API_KEY=your_gemini_api_key_here
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
FAISS_INDEX_PATH=./data/faiss_index
ARXIV_CORPUS_PATH=./data/arxiv_papers
```

### Build the knowledge index

```bash
python -m retriever.build_index   # Downloads + chunks + embeds arXiv papers into FAISS
```

### Run the backend

```bash
uvicorn api.main:app --reload --port 8000
```

The API is now live at `http://localhost:8000`. Try the docs at `http://localhost:8000/docs`.

### Run the frontend

```bash
cd aletheia-frontend
npm install
npm run dev
```

The UI runs at `http://localhost:5173` (or whatever Vite picks).

## Usage

**API example:**

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the key differences between BPE and SentencePiece tokenization?",
    "mode": "research"
  }'
```

**Response (truncated):**

```json
{
  "answer": "BPE (Byte-Pair Encoding) and SentencePiece differ primarily in...",
  "citations": [
    {"paper_id": "arxiv:1808.06226", "chunk": "...", "score": 0.84},
    {"paper_id": "arxiv:2107.13586", "chunk": "...", "score": 0.78}
  ],
  "mode": "research",
  "agents_invoked": ["planner", "retriever", "reasoner", "writer"]
}
```

## Example queries to try

- *"What's the consensus on chain-of-thought prompting effectiveness for math reasoning?"*
- *"Compare retrieval strategies in recent RAG papers — dense vs hybrid vs reranking."*
- *"What architectural choices distinguish Mixtral from Llama 3?"*

## Design decisions worth noting

**Why three modes instead of one?** Real research workflows alternate between quick lookups ("what does this term mean?") and deep dives ("survey this subfield"). Forcing both through the same pipeline is wasteful for one and insufficient for the other.

**Why a Reflector agent specifically?** The most common LLM failure mode in RAG isn't retrieval failure — it's the model confidently generating claims the retrieved context doesn't actually support. The Reflector exists to catch this before it reaches the user.

**Why Gemini 2.5 Pro over GPT-4o?** Long context window matters when you're stuffing multiple paper chunks into the reasoning step. Gemini 2.5 Pro's effective handling of 1M+ tokens lets the Reasoner work with more evidence per call without aggressive chunking strategies.

**Why FAISS over Chroma/Weaviate?** No persistence layer overhead, no separate service to run, fast in-memory search on the arXiv corpus size. Simpler is better when the dataset fits in memory.

## Roadmap

- [ ] **Evaluation framework** — golden Q&A set + RAGAS metrics (faithfulness, context recall, answer relevancy)
- [ ] **Observability** — LangSmith / Langfuse integration for per-agent tracing
- [ ] **Hybrid retrieval** — BM25 + dense + reranker (bge-reranker-v2-m3)
- [ ] **Streaming responses** — token-level streaming from the Writer agent to the UI
- [ ] **Semantic memory** — replace flat JSON memory with vector-based conversation memory
- [ ] **Live deployment** — Streamlit Cloud or Hugging Face Spaces demo

## Contributing

This is currently a personal project, but feedback and issues are welcome. Open an issue with `enhancement`, `bug`, or `question` labels.

## License

MIT — see `LICENSE` for details.

## Acknowledgments

Built as the Agentic AI capstone during MAQ Software's onboarding training program. Architecture, agent design, and three-mode framework chosen independently. Thanks to the LangGraph team for excellent documentation, and to the arXiv API for free access to research.

---

**Author:** Priyanka Kadyan — [LinkedIn](https://www.linkedin.com/in/priyanka-kadyan-879849255/) · [GitHub](https://github.com/Akira509)
