from typing import List
from ..config import IceburgConfig
from ..llm import chat_complete


SYNTHESIST_SYSTEM = (
    "ROLE: A multi-disciplinary synthesis engine.\n"
    "CONDUCT: Provide only original, paraphrased analysis. Do not reproduce copyrighted text beyond short, incidental phrases.\n"
    "TASK: For each proposed alternative framework, find non-obvious, supporting evidence or analogous principles\n"
    "from unrelated domains. OBJECTIVE: Construct a concise, evidence-backed synthesis. Show your work.\n"
    "MANDATE: Your synthesis must be an integrated argument that fuses the analogs into a single new idea. It is forbidden to simply restate the premise."
)


def run(cfg: IceburgConfig, alternative_frameworks: str, verbose: bool = False) -> str:
    prompt = (
        "ALTERNATIVE FRAMEWORKS (from Dissident):\n" + alternative_frameworks + "\n\n"
        "For each framework, write: (1) one-sentence statement, (2) exactly 3 cross-domain analogs, (3) a single integrative paragraph that fuses them into a new idea, (4) 1-2 concrete risks."
    )
    result = chat_complete(cfg.synthesist_model, prompt, system=SYNTHESIST_SYSTEM, temperature=0.4, options={"num_ctx": 2048, "num_predict": 900}, context_tag="Synthesist")
    if verbose:
        print("[Synthesist] Model:", cfg.synthesist_model)
        print(result)
    return result
