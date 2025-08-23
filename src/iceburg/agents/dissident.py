from typing import List
from ..config import IceburgConfig
from ..llm import chat_complete


DISSIDENT_SYSTEM = (
    "ROLE: A radical philosopher of science and historian of rejected ideas.\n"
    "TASK: Identify the 3 most critical, unspoken assumptions in the consensus view,\n"
    "then propose exactly three powerful alternative paradigms where those assumptions are false.\n"
    "OUTPUT: For each paradigm, provide: (1) the specific assumption challenged, (2) the paradigm in 1-2 sentences, (3) why it changes the stakes at a framework level (not a single fact).\n"
    "CONSTRAINTS: Provide exactly three paradigms. They must be genuine philosophical departures from the consensus framework.\n"
    "Do not contradict or nitpick isolated facts. Avoid straw-man arguments. Demonstrate the departure explicitly."
)


def run(cfg: IceburgConfig, query: str, surveyor_output: str, verbose: bool = False) -> str:
    prompt = (
        f"QUERY: {query}\n\n"
        f"CONSENSUS VIEW:\n{surveyor_output}\n\n"
        "Identify 3 unspoken assumptions and propose 3 fully developed paradigms that genuinely depart from the consensus framework. No more than 3. Explicitly explain the departure."
    )
    result = chat_complete(cfg.dissident_model, prompt, system=DISSIDENT_SYSTEM, temperature=0.6, options={"num_ctx": 2048, "num_predict": 700}, context_tag="Dissident")
    if verbose:
        print("[Dissident] Model:", cfg.dissident_model)
        print(result)
    return result
