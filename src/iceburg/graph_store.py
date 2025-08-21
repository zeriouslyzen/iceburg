from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, Iterable, Tuple, List
import networkx as nx

from .config import IceburgConfig


class KnowledgeGraph:
    def __init__(self, cfg: IceburgConfig):
        self._cfg = cfg
        self._graph_dir: Path = cfg.data_dir / "graph"
        self._graph_dir.mkdir(parents=True, exist_ok=True)
        self._graph_path = self._graph_dir / "iceburg.graphml"
        self._G = nx.MultiDiGraph()
        if self._graph_path.exists():
            try:
                self._G = nx.read_graphml(self._graph_path)
            except Exception:
                self._G = nx.MultiDiGraph()

    def add_synthesis(self, title: str, domains: Iterable[str], principle: str, evidence: Iterable[Tuple[str, str]]):
        if not self._G.has_node(title):
            self._G.add_node(title, type="synthesis")
        for domain in domains:
            if not self._G.has_node(domain):
                self._G.add_node(domain, type="domain")
            self._G.add_edge(title, domain, type="touches")
        if principle:
            if not self._G.has_node(principle):
                self._G.add_node(principle, type="principle")
            self._G.add_edge(title, principle, type="implies")
        for a, b in evidence:
            if not self._G.has_node(a):
                self._G.add_node(a, type="evidence")
            if not self._G.has_node(b):
                self._G.add_node(b, type="evidence")
            self._G.add_edge(a, b, type="supports")
        self._persist()

    def recurring_principles(self, min_degree: int = 2) -> List[str]:
        result: List[str] = []
        for node, data in self._G.nodes(data=True):
            if data.get("type") == "principle" and self._G.degree(node) >= min_degree:
                result.append(node)
        return result

    def _persist(self) -> None:
        try:
            nx.write_graphml(self._G, self._graph_path)
        except Exception:
            pass
