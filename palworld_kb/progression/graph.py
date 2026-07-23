from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Any, Optional


class EdgeType:
    requires = "requires"
    unlocks = "unlocks"
    crafted_by = "crafted-by"
    built_from = "built-from"
    produced_by = "produced-by"
    operated_by = "operated-by"
    obtained_by = "obtained-by"
    bred_from = "bred-from"
    captured_from = "captured-from"
    defeated_before = "defeated-before"
    enables = "enables"
    recommends = "recommends"
    conflicts_with = "conflicts-with"


class NodeType:
    pal = "pal"
    technology = "technology"
    item = "item"
    recipe = "recipe"
    material = "material"
    facility = "facility"
    encounter = "encounter"
    capability = "capability"
    planner_action = "planner_action"


@dataclass
class Edge:
    source: str = ""
    target: str = ""
    edge_type: str = ""
    derived: bool = False
    confidence: str = "source_confirmed"
    provenance: str = ""

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "target": self.target,
            "edge_type": self.edge_type,
            "derived": self.derived,
            "confidence": self.confidence,
        }


@dataclass
class Node:
    node_id: str = ""
    node_type: str = ""
    label: str = ""

    def to_dict(self) -> dict:
        return {"node_id": self.node_id, "node_type": self.node_type, "label": self.label}


class DependencyGraph:
    def __init__(self):
        self.nodes: dict[str, Node] = {}
        self.edges: list[Edge] = []
        self._outgoing: dict[str, list[Edge]] = defaultdict(list)
        self._incoming: dict[str, list[Edge]] = defaultdict(list)

    def add_node(self, node_id: str, node_type: str, label: str = "") -> None:
        if node_id not in self.nodes:
            self.nodes[node_id] = Node(node_id, node_type, label or node_id)

    def add_edge(
        self,
        source: str,
        target: str,
        edge_type: str,
        derived: bool = False,
        confidence: str = "source_confirmed",
        provenance: str = "",
    ) -> None:
        if source not in self.nodes:
            self.add_node(source, "unknown")
        if target not in self.nodes:
            self.add_node(target, "unknown")
        edge = Edge(source, target, edge_type, derived, confidence, provenance)
        self.edges.append(edge)
        self._outgoing[source].append(edge)
        self._incoming[target].append(edge)

    def get_outgoing(self, node_id: str) -> list[Edge]:
        return list(self._outgoing.get(node_id, []))

    def get_incoming(self, node_id: str) -> list[Edge]:
        return list(self._incoming.get(node_id, []))

    def forward_traverse(self, start: str, edge_type: Optional[str] = None) -> list[str]:
        visited: set[str] = set()
        queue: deque[str] = deque([start])
        result: list[str] = []
        while queue:
            current = queue.popleft()
            if current in visited:
                continue
            visited.add(current)
            if current != start:
                result.append(current)
            for edge in self._outgoing.get(current, []):
                if edge_type is None or edge.edge_type == edge_type:
                    if edge.target not in visited:
                        queue.append(edge.target)
        return result

    def reverse_traverse(self, start: str, edge_type: Optional[str] = None) -> list[str]:
        visited: set[str] = set()
        queue: deque[str] = deque([start])
        result: list[str] = []
        while queue:
            current = queue.popleft()
            if current in visited:
                continue
            visited.add(current)
            if current != start:
                result.append(current)
            for edge in self._incoming.get(current, []):
                if edge_type is None or edge.edge_type == edge_type:
                    if edge.source not in visited:
                        queue.append(edge.source)
        return result

    def find_cycles(self) -> list[list[str]]:
        white: set[str] = set(self.nodes.keys())
        grey: set[str] = set()
        black: set[str] = set()
        cycles: list[list[str]] = []
        parent: dict[str, Optional[str]] = {}

        def dfs(node: str) -> None:
            white.discard(node)
            grey.add(node)
            for edge in self._outgoing.get(node, []):
                if edge.target in grey:
                    cycle: list[str] = []
                    cur: Optional[str] = node
                    while cur is not None:
                        cycle.append(cur)
                        if cur == edge.target:
                            break
                        cur = parent.get(cur)
                    if cycle:
                        cycle.reverse()
                        cycles.append(cycle)
                elif edge.target in white:
                    parent[edge.target] = node
                    dfs(edge.target)
            grey.discard(node)
            black.add(node)

        while white:
            node = next(iter(white))
            parent[node] = None
            dfs(node)
        return cycles

    def find_missing_references(self) -> list[str]:
        missing: list[str] = []
        for edge in self.edges:
            if edge.source not in self.nodes:
                missing.append(f"source:{edge.source}")
            if edge.target not in self.nodes:
                missing.append(f"target:{edge.target}")
        return list(set(missing))

    def get_min_confidence(self, node_id: str) -> str:
        confidence_order = {"cross_referenced": 3, "source_confirmed": 2,
                            "unverified": 1, "contested": 0}
        min_conf = "cross_referenced"
        for edge in self._incoming.get(node_id, []):
            if confidence_order.get(edge.confidence, 0) < confidence_order.get(min_conf, 3):
                min_conf = edge.confidence
        return min_conf

    def node_count(self) -> int:
        return len(self.nodes)

    def edge_count(self) -> int:
        return len(self.edges)

    def to_dict(self) -> dict:
        return {
            "node_count": self.node_count(),
            "edge_count": self.edge_count(),
            "nodes": {nid: n.to_dict() for nid, n in self.nodes.items()},
            "edges": [e.to_dict() for e in self.edges],
        }
