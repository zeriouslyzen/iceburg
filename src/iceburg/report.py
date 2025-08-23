from typing import List


def format_iceberg_report(consensus: str, alternatives: str, syntheses: str, principle: str) -> str:
    sections: List[str] = []
    sections.append("### Layer 1 — Surveyor (Consensus Reality)\n\n" + consensus.strip())
    sections.append("### Layer 2 — Dissident (Assumptions & Alternatives)\n\n" + alternatives.strip())
    # Inject a marker for scrutineer presence within the synthesis block for now
    sections.append("### Layer 3 — Synthesist (Cross-Domain Evidence)\n\n" + syntheses.strip())
    sections.append("### Layer 4 — Oracle (Evidence-Weighted Principle)\n\n" + principle.strip())
    return "\n\n---\n\n".join(sections) + "\n"
