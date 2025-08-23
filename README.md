# Iceberg Protocol

Militant multi-agent analysis pipeline on local models via Ollama. Four-layer adversarial synthesis: Surveyor, Dissident, Synthesist, Oracle.

## Requirements
- macOS with Python 3.10+
- Ollama installed and running (`brew install ollama`; start app or `ollama serve`)
- Models (recommended):
  - `llama3.1:8b` (Surveyor)
  - `llama3.1:8b` or `mistral:latest` (Dissident)
  - `llama3:70b-instruct` (Synthesist/Oracle; use the strongest local model available)
  - `nomic-embed-text` (embeddings)

Pull models:
```bash
ollama pull llama3.1:8b
ollama pull mistral:latest
ollama pull llama3:70b-instruct
ollama pull nomic-embed-text
```

## Install
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Configuration
Environment variables (optional):
- `ICEBURG_SURVEYOR_MODEL` (default: `llama3.1:8b`)
- `ICEBURG_DISSIDENT_MODEL` (default: `mistral:7b-instruct`)
- `ICEBURG_SYNTHESIST_MODEL` (default: `llama3:70b-instruct`)
- `ICEBURG_ORACLE_MODEL` (default: `llama3:70b-instruct`)
- `ICEBURG_EMBED_MODEL` (default: `nomic-embed-text`)
- `ICEBURG_DATA_DIR` (default: `./data`)
- `ICEBURG_ENABLE_WEB` (default: `0`). Set to `1` to enable arXiv-backed scientific search in Scrutineer.
- `ICEBURG_ENABLE_PDF` (default: `0`). Set to `1` to enable PDF quote extraction when available.
- `ICEBURG_ENABLE_CODE_GENERATION` (default: `0`). Set to `1` to enable Weaver agent code generation.

Models auto-fallback to installed equivalents. Hybrid mode prefers 8B for Surveyor/Dissident and larger models for Synthesist/Oracle.

## Usage
Run standard analysis:
```bash
iceburg run "What are the strategic risks of centralized satellite internet control?"
```

Run with verbose reasoning printing each layer’s output:
```bash
iceburg run -v "how does bioelectric energy form in the body, what does it really do?"
```

Run fast (smallest available models; minimal retrieval):
```bash
iceburg run --fast -v "question here"
```

Run hybrid (small models for L1–L2, large for L3–L4):
```bash
iceburg run --hybrid -v "question here"
```

Enable Scrutineer with web-backed literature search and strict evidence discipline:
```bash
ICEBURG_ENABLE_WEB=1 iceburg run --hybrid -v --evidence-strict --domain biophysics,neuroscience "question here"
```

Ingest local corpus for retrieval:
```bash
iceburg ingest ./docs ./notes --source local
```

Enable code generation with Weaver agent:
```bash
ICEBURG_ENABLE_CODE_GENERATION=1 iceburg run "Your analysis query"
```

## CLI Flags
- `--fast`: smallest models, minimal retrieval
- `--hybrid`: small models for L1–L2, large for L3–L4
- `-v/--verbose`: print each layer’s reasoning
- `--evidence-strict`: enforce per-claim citations and framing mapping (A→Conclusion, B→Theory, C→Hypothesis)
- `--domain`: comma-separated domain tags to filter memory (e.g., `biophysics,neuroscience`)
- `--no-web`: disable Scrutineer web search
- `--pdf-quotes`: enable PDF quote extraction (if available)

## Logging
- All LLM prompts/responses are timestamped and logged.
  - Console: `[TIME] <Agent> start <UTC_ISO> ... end ... duration=<ms>`
  - File: JSONL at `data/logs/prompts.jsonl` with fields: `ts_start`, `ts_end`, `duration_ms`, `model`, `context`, `options`, `input.system`, `input.prompt`, `output.text`.

## Behavior
- Retrieval store persists under `data/chroma`. Knowledge graph persists under `data/graph/iceburg.graphml`.
- Oracle outputs a single JSON object and persists principles to both the graph and the vector store. Prior principles are provided to the Oracle as context on future runs.
- V4 upgrade: Scrutineer (Layer 3.5) grounds syntheses by rating evidence using targeted literature search (arXiv when enabled). Oracle becomes evidence-weighted and frames results as Conclusion/Theory/Hypothesis accordingly. Predictions and study design are required in Oracle output.
- Hybrid mode is the default operational recommendation for deep synthesis with acceptable latency.

## Advanced Features

### **Research Chat Mode**
Fast Q&A that bypasses the full four-layer protocol for quick research questions. Uses Surveyor + RAG for rapid responses.

### **Weaver Agent (Code Generation)**
Automatically generates executable code from discovered principles. Optional feature that can be enabled via configuration.

### **Emergence Intelligence System**
Automatically detects, compresses, and stores emergent insights from analysis runs. Generates training data for new AI models.

### **Enhanced CLI**
New commands for accessing advanced features:
- `iceburg chat`: Quick research mode
- `iceburg weave`: Code generation
- `iceburg intelligence`: View collected insights

## Developer Log
- V1: Baseline four-layer pipeline (Surveyor, Dissident, Synthesist, Oracle). Local Ollama integration. Chroma vector store. NetworkX graph persistence.
- V2: Prompt hardening. Synthesist forced to produce integrative synthesis. Oracle emits strict JSON and persists principles. Fast mode and verbose terminal reasoning. Model auto-fallback.
- V3: Hybrid engine selection (8B for L1–L2, larger for L3–L4). Oracle memory activated (prior principles surfaced and used). Surveyor default upgraded to 8B for factual reliability. Dissident constraints enforce genuine framework departures.
- V4: Scrutineer added (Layer 3.5) with optional arXiv search; Oracle upgraded to evidence-weighted meta-analysis with Conclusion/Theory/Hypothesis framing; timestamped logging of all prompts.
- V5: **Research Chat Mode** - Fast Q&A bypassing full protocol; **Weaver Agent** - Code generation from discovered principles; **Emergence Intelligence System** - Automatic detection and compression of insights; **Enhanced CLI** - New commands for chat, code generation, and intelligence viewing.

by Jack Danger signal@jackdanger.dev
