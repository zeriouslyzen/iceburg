from __future__ import annotations
from typing import List, Dict, Any
import json

from ..config import IceburgConfig
from ..llm import chat_complete
from ..tools.science_search import search_scientific_literature


SCRUTINEER_SYSTEM = (
    "ROLE: A skeptical, rigorous scientific peer-reviewer and research librarian.\n"
    "TASK: Determine the evidentiary basis for the proposed concepts.\n"
    "PROCESS:\n"
    "1) Deconstruct the input into 1-3 precise scientific claims.\n"
    "2) For each claim, assess evidence as [A]=Well-Established, [B]=Plausible/Analogous, [C]=Highly Speculative.\n"
    "3) Provide up to 3 citations per claim (arXiv ID/DOI/URL) with ≤2-sentence quote or method note; include page/figure if applicable.\n"
    "OUTPUT: JSON object with 'claims': [ { 'text', 'evidence_level', 'citations': [ { 'id_or_url', 'quote', 'page_or_figure?', 'method_note?' } ] } ]."
)


def run(cfg: IceburgConfig, synthesis: str, verbose: bool = False) -> str:
    claim_prompt = (
        "From the following synthesis, extract 1-3 precise, testable scientific claims as short sentences.\n"
        "Return them as a JSON array of strings.\n\nSYNTHESIS:\n" + synthesis
    )
    claims_json = chat_complete(cfg.surveyor_model, claim_prompt, system="You output only JSON arrays of strings.", temperature=0.1, options={"num_ctx": 1024, "num_predict": 120}, context_tag="Scrutineer:claims").strip()
    try:
        start = claims_json.find("[")
        end = claims_json.rfind("]")
        claim_texts: List[str] = json.loads(claims_json[start:end+1]) if start != -1 and end != -1 else []
    except Exception:
        claim_texts = []

    results: List[Dict[str, Any]] = []
    for text in claim_texts[:3]:
        hits = search_scientific_literature(text, max_results=3)
        citations: List[Dict[str, str]] = []
        for h in hits:
            id_or_url = h.get("url") or h.get("title") or ""
            quote = (h.get("summary") or "").split(".")
            quote_out = ". ".join([s.strip() for s in quote[:2] if s.strip()])
            citations.append({
                "id_or_url": id_or_url,
                "quote": quote_out,
            })
        rating_prompt = (
            f"CLAIM: {text}\n\nCITATIONS:\n" + "\n".join(f"- {c['id_or_url']}: {c['quote']}" for c in citations) + "\n\n"
            "Assign one evidence_level [A|B|C] and provide a one-sentence justification. Output JSON: {evidence_level, justification}."
        )
        rating = chat_complete(cfg.surveyor_model, rating_prompt, system="You output only minimal JSON.", temperature=0.2, options={"num_ctx": 1024, "num_predict": 120}, context_tag="Scrutineer:rate")
        try:
            start = rating.find("{")
            end = rating.rfind("}")
            rj = json.loads(rating[start:end+1]) if start != -1 and end != -1 else {}
            level = str(rj.get("evidence_level") or "C").strip().upper().replace("[", "").replace("]", "")[:1]
        except Exception:
            level = "C"
        results.append({
            "text": text,
            "evidence_level": level,
            "citations": citations[:3],
        })

    out = {"claims": results}
    output = json.dumps(out)
    if verbose:
        print("[Scrutineer] Model:", cfg.surveyor_model)
        print(output)
    return output
