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

Ingest local corpus for retrieval:
```bash
iceburg ingest ./docs ./notes --source local
```

## Behavior
- Retrieval store persists under `data/chroma`. Knowledge graph persists under `data/graph/iceburg.graphml`.
- Oracle outputs a single JSON object and persists principles to both the graph and the vector store. Prior principles are provided to the Oracle as context on future runs.
- Hybrid mode is the default operational recommendation for deep synthesis with acceptable latency.

## Developer Log
- V1: Baseline four-layer pipeline (Surveyor, Dissident, Synthesist, Oracle). Local Ollama integration. Chroma vector store. NetworkX graph persistence.
- V2: Prompt hardening. Synthesist forced to produce integrative synthesis. Oracle emits strict JSON and persists principles. Fast mode and verbose terminal reasoning. Model auto-fallback.
- V3: Hybrid engine selection (8B for L1–L2, larger for L3–L4). Oracle memory activated (prior principles surfaced and used). Surveyor default upgraded to 8B for factual reliability. Dissident constraints enforce genuine framework departures.

by Jack Danger signal@jackdanger.dev
