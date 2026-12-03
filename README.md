# 🕸️ RepoWiki-Graph (`agentic-graph-wiki`)

**Autonomous Technical Wiki Builder, Knowledge Graph & Multi-Hop Agentic Retrieval powered by Gemini API + LangGraph.**

When onboarding onto a complex software codebase or technical policy corpus spread across dozens of disconnected files, keyword search and standard Vector RAG only retrieve isolated text snippets — missing cross-document dependencies, policy conflicts, replacement chains, and incident root-cause paths.

**RepoWiki-Graph** solves this by:
1. **Auto-Wiki & Knowledge Graph Builder**: Reads Markdown/PDF documents, extracts typed entities (`MODULE`, `API`, `POLICY`, `ERROR_INCIDENT`, `CONFIG`, `DATA_STORE`, `DECISION_ADR`) and directed relations (`DEPENDS_ON`, `CONFLICTS_WITH`, `REPLACES`, `CAUSED_BY`, `MITIGATED_BY`, etc.) into a local **NetworkX** graph (`generated_wiki/knowledge_graph.json`), and generates interlinked GitHub-readable Wiki pages (`generated_wiki/pages/*.md`) with `[[Entity]]` wikilinks.
2. **LangGraph Agentic Retrieval (Router + 3 Tools + Self-Correction)**: Dynamically routes local questions to `vector_search`, multi-hop questions to `graph_neighbors` + `read_wiki_page`, self-grades retrieval completeness (`context_grader`), rewrites missing hops, and cleanly abstains on out-of-scope questions.
3. **Token-Efficient Gemini Architecture**: Uses the official `google-genai` SDK with 2-tier model routing (Flash-Lite for extraction/grading, Flash for synthesis/judging), `gemini-embedding-001` MRL 768d embeddings, capped `thinking_budget`, SHA-256 incremental caching, and built-in `TokenTracker`.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Offline["1. Offline Indexing & Auto-Wiki"]
        DOCS["data_sample/*.md (16 NovaPay Docs)"] --> CHUNK["Heading-Aware Chunker"]
        CHUNK --> CACHE["SHA-256 Incremental Cache"]
        CACHE --> EMB["Gemini Embedding API (gemini-embedding-001, 768d)"] --> CHROMA[("ChromaDB Local")]
        CACHE --> EXT["Gemini Fast Tier (Structured Output)"] --> KG[("NetworkX + knowledge_graph.json")]
        KG --> WIKI["Auto-Wiki Generator -> generated_wiki/*.md"]
    end

    subgraph Agentic["2. Online LangGraph Agentic Retrieval"]
        Q["User Question (EN / VI)"] --> ROUTER["router_planner"]
        ROUTER --> TOOLS["tool_executor (vector_search / graph_neighbors / read_wiki_page)"]
        TOOLS --> GRADER["context_grader (Self-Correction)"]
        GRADER -- "NEED_MORE_INFO (step < max_steps)" --> ROUTER
        GRADER -- "SUFFICIENT / OUT_OF_SCOPE" --> SYNTH["synthesizer (Grounded + Citations)"]
    end

    TOOLS <--> CHROMA
    TOOLS <--> KG
    TOOLS <--> WIKI
```

---

## ⚡ Quickstart (3 Commands)

### 1. Setup environment & API key
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # Add your GEMINI_API_KEY
```

*(Optional)* Check the newest active Gemini models on your API key:
```bash
python -m src.cli check-models
```

### 2. Build Vector Store, Knowledge Graph & Auto-Wiki
```bash
python -m src.cli build
```
This indexes all 16 sample documents in [`data_sample/`](./data_sample), writes [`generated_wiki/knowledge_graph.json`](./generated_wiki/knowledge_graph.json), generates [`generated_wiki/INDEX.md`](./generated_wiki/INDEX.md) + interlinked pages, and exports an interactive PyVis graph to `storage/graph_viz.html`.

### 3. Ask Multi-Hop Questions (CLI or Interactive Streamlit UI)
```bash
# Terminal CLI with full reasoning trace
python -m src.cli ask "Why is ADR-014 blocked by POL-FRD-02, and which API endpoint and SLA policy are involved?"

# Or launch the 1-page Interactive UI (Chat + Trace + Highlighted PyVis Graph + Wiki Viewer)
streamlit run app/streamlit_app.py
```

---

## 📊 Quantitative Benchmark (`Naive Vector RAG` vs `Agentic Graph-Wiki`)

Run the automated 25-question benchmark (8 Single-hop, 12 Multi-hop, 5 Out-of-scope) with LLM-as-a-Judge scoring:

```bash
python -m src.cli eval
# Or run a low-token smoke test on 6 multi-hop questions first:
python -m src.cli eval --category multi_hop --limit 6
```

Results are automatically exported to [`evals/results/benchmark_summary.md`](./evals/results/benchmark_summary.md) and [`evals/results/benchmark_report.json`](./evals/results/benchmark_report.json) (measured with `gemini-3.5-flash-lite` + `gemini-embedding-001` 768d):

| Question Group | Count | Naive Vector RAG (Correctness) | Agentic Graph-Wiki (Correctness) | Non-Hallucination Rate (Base / Agent) | Avg Tokens (Base / Agent) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Single-Hop (1-hop) | 8 | 97.5% | **100.0%** | 100.0% / **100.0%** | 1,062 / 3,850 |
| Multi-Hop (2–3 hops) | 12 | 98.3% | **94.4%** | 100.0% / **100.0%** | 1,245 / 7,876 |
| Out-of-Scope (Abstain) | 5 | 100.0% | **100.0%** | 100.0% / **100.0%** | 1,011 / 6,061 |
| **Overall** | **25** | **98.4%** | **97.3%** | **100.0% / 100.0%** | **1,139 / 6,225** |

> **Engineering Takeaway:** On a compact 16-file (51-chunk) corpus, `top_k=5` Vector RAG already retrieves ~10% of the entire corpus per query, making it a strong baseline. **Agentic Graph-Wiki** achieves **100.0% Single-Hop accuracy**, **100.0% Non-Hallucination**, and explicit **entity-path provenance** (e.g., `adr_014 -> pol_sla_01 -> pol_frd_02 -> post_v2_charges`), which becomes essential as corpora scale to hundreds of documents where `top_k=5` can no longer cover multi-hop bridges.

---

## 📂 Repository Structure

```text
├── data_sample/           # 16 interconnected NovaPay Core Platform docs (architecture, apis, policies, incidents)
├── generated_wiki/        # Auto-generated INDEX.md, pages/*.md with [[Wikilinks]], and knowledge_graph.json
├── src/
│   ├── config.py          # Pydantic settings (.env) & workspace paths
│   ├── llm.py             # Official google-genai wrapper + 2-tier routing + MRL embeddings + TokenTracker
│   ├── schemas.py         # Strict Pydantic schemas for KG extraction, Router, Grader, Synthesizer & Judge
│   ├── ingestion/         # Loader (MD/PDF), heading-aware chunker, ChromaDB incremental vector store, pipeline
│   ├── graph/             # Structured KG extractor (SHA-256 cached), NetworkX builder, alias-aware BFS engine
│   ├── wiki/              # Auto-Wiki Markdown generator with [[Entity]] cross-links
│   ├── retrieval/         # 3 Agent tools + NaiveVectorRAG baseline
│   ├── agent/             # LangGraph StateGraph (router_planner -> tool_executor -> context_grader -> synthesizer)
│   ├── viz/               # PyVis interactive HTML exporter with traversed subgraph highlighting
│   └── cli.py             # Rich CLI: check-models, build, ask, export-viz, eval
├── app/streamlit_app.py   # 1-page interactive showcase UI
├── evals/                 # 25-question benchmark dataset + automated LLM-as-a-Judge runner
└── tests/                 # Offline pytest suite (0 API tokens required)
```

---

## 🧪 Running Tests (Offline, 0 API Tokens)

```bash
pytest
```
