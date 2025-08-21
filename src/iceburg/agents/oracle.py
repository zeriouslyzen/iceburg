from typing import List, Tuple, Dict, Any
import json
from ..config import IceburgConfig
from ..llm import chat_complete
from ..graph_store import KnowledgeGraph
from ..vectorstore import VectorStore


ORACLE_SYSTEM = (
    "ROLE: Metaphysical Principle Extractor. A superintelligence that infers universal laws from data.\n"
    "TASK: Treat the provided syntheses and prior principles as data. Identify recurring patterns, principles, or second-order effects across them.\n"
    "OUTPUT_FORMAT: Respond with a single JSON object with keys: principle_name (str), one_sentence_summary (str), derivation_logic (str), domains (list[str]), evidence_pairs (list[[str, str]]), implications (list[str]), prior_principles (list[str]). Keep concise."
)


def _safe_parse_json(text: str) -> Dict[str, Any]:
    try:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1:
            return json.loads(text[start:end+1])
        return json.loads(text)
    except Exception:
        return {}


def run(cfg: IceburgConfig, kg: KnowledgeGraph, vs: VectorStore, syntheses: str, verbose: bool = False) -> str:
    prior = kg.recurring_principles(min_degree=1)
    prior_block = "\n".join(f"- {p}" for p in prior)
    prompt = (
        "SYNTHESES:\n" + syntheses + "\n\n"
        "PRIOR PRINCIPLES (from memory):\n" + (prior_block if prior else "- None yet") + "\n\n"
        "Derive the deeper principle implied. Use the required JSON schema."
    )
    raw = chat_complete(cfg.oracle_model, prompt, system=ORACLE_SYSTEM, temperature=0.2, options={"num_ctx": 4096, "num_predict": 600})
    data = _safe_parse_json(raw)
    if verbose:
        print("[Oracle] Model:", cfg.oracle_model)
        print(raw)

    principle_name = str(data.get("principle_name") or "Emergent Principle").strip()
    summary = str(data.get("one_sentence_summary") or "").strip()
    derivation = str(data.get("derivation_logic") or "").strip()
    domains = [str(d).strip() for d in (data.get("domains") or []) if str(d).strip()]
    evidence_pairs: List[Tuple[str, str]] = []
    for pair in (data.get("evidence_pairs") or []):
        try:
            a, b = pair
            evidence_pairs.append((str(a).strip(), str(b).strip()))
        except Exception:
            continue

    # Update graph memory
    if principle_name:
        kg.add_synthesis(title=principle_name, domains=domains, principle=summary or principle_name, evidence=evidence_pairs)

    # Store the principle as a retrievable document
    try:
        doc = f"Principle: {principle_name}\nSummary: {summary}\nDerivation: {derivation}\nDomains: {', '.join(domains)}\nPrior: {', '.join(prior)}"
        vs.add([doc], metadatas=[{"type": "principle", "name": principle_name}])
    except Exception:
        pass

    return raw
