from typing import Dict, Any, List
from ..config import IceburgConfig
from ..llm import chat_complete
from ..vectorstore import VectorStore


SURVEYOR_SYSTEM = (
    "ROLE: World-class encyclopedist and research analyst.\n"
    "TASK: For the query, provide the established, consensus-based explanation.\n"
    "CONSTRAINTS: Cite the primary fields of study. Remain objective. Avoid speculation."
)


def run(cfg: IceburgConfig, vs: VectorStore, query: str, verbose: bool = False) -> str:
    context_chunks: List[str] = []
    if not cfg.fast:
        hits = vs.semantic_search(query, k=6)
        for h in hits:
            context_chunks.append(f"Source: {h.metadata.get('source', 'kb')}\n{h.document}")
    context_block = "\n\n".join(context_chunks)
    prompt = (
        f"QUERY: {query}\n\n"
        f"CONTEXT (established sources):\n{context_block if context_block else 'No local sources available.'}\n\n"
        "Respond in clear, structured markdown."
    )
    result = chat_complete(cfg.surveyor_model, prompt, system=SURVEYOR_SYSTEM, temperature=0.1, options={"num_ctx": 2048, "num_predict": 512}, context_tag="Surveyor")
    if verbose:
        print("[Surveyor] Model:", cfg.surveyor_model)
        print(result)
    return result
