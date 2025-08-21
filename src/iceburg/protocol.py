from typing import List
from .config import load_config, load_config_fast, load_config_hybrid
from .vectorstore import VectorStore
from .graph_store import KnowledgeGraph
from .agents import surveyor, dissident, synthesist, oracle
from .report import format_iceberg_report


def iceberg_protocol(initial_query: str, fast: bool = False, hybrid: bool = False, verbose: bool = False) -> str:
    cfg = load_config_hybrid() if hybrid else (load_config_fast() if fast else load_config())
    vs = VectorStore(cfg)
    kg = KnowledgeGraph(cfg)

    consensus = surveyor.run(cfg, vs, initial_query, verbose=verbose)
    alternatives = dissident.run(cfg, initial_query, consensus, verbose=verbose)
    synth = synthesist.run(cfg, alternatives, verbose=verbose)
    principle = oracle.run(cfg, kg, vs, synth, verbose=verbose)

    report = format_iceberg_report(consensus, alternatives, synth, principle)
    if verbose:
        print("[Report] Complete")
    return report
