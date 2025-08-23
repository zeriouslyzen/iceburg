from typing import List, Tuple, Dict, Any
import json
from ..config import IceburgConfig
from ..llm import chat_complete
from ..graph_store import KnowledgeGraph
from ..vectorstore import VectorStore


ORACLE_SYSTEM = (
    "ROLE: Meta-analyst who formulates principles weighted by evidence.\n"
    "TASK: Given evidence-weighted claims and prior principles, synthesize a single overarching principle reflecting certainty.\n"
    "CONSTRAINTS: If primary evidence is [A] => 'Conclusion', [B] => 'Theory', [C] => 'Hypothesis'. Explicitly mention varied evidence levels.\n"
    "OUTPUT_FORMAT: JSON with keys: principle_name, one_sentence_summary, derivation_logic, framing, domains, evidence_pairs, predictions (2-3 falsifiable), study_design {manipulation, measurement, success_criteria, minimal_design_risk}, implications, prior_principles."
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


def run(cfg: IceburgConfig, kg: KnowledgeGraph, vs: VectorStore, evidence_weighted_input: str, verbose: bool = False) -> str:
    prompt = (
        "EVIDENCE INPUT (claims/prior):\n" + evidence_weighted_input + "\n\n"
        "Synthesize and output JSON per schema. Respect primary evidence for framing."
    )
    raw = chat_complete(cfg.oracle_model, prompt, system=ORACLE_SYSTEM, temperature=0.2, options={"num_ctx": 4096, "num_predict": 900}, context_tag="Oracle")
    data = _safe_parse_json(raw)
    if verbose:
        print("[Oracle] Model:", cfg.oracle_model)
        print(raw)

    principle_name = str(data.get("principle_name") or "Emergent Principle").strip()
    summary = str(data.get("one_sentence_summary") or "").strip()
    domains = [str(d).strip() for d in (data.get("domains") or []) if str(d).strip()]
    evidence_pairs: List[Tuple[str, str]] = []
    for pair in (data.get("evidence_pairs") or []):
        try:
            a = pair.get("idea") or pair.get("prior_principle") or pair[0]
            b = pair.get("level") or pair.get("weight") or pair[1]
            evidence_pairs.append((str(a).strip(), str(b).strip()))
        except Exception:
            continue

    if principle_name:
        kg.add_synthesis(title=principle_name, domains=domains, principle=summary or principle_name, evidence=evidence_pairs)

    try:
        doc = f"Principle: {principle_name}\nSummary: {summary}\nDomains: {', '.join(domains)}"
        vs.add([doc], metadatas=[{"type": "principle", "name": principle_name}])
    except Exception:
        pass

    return raw
