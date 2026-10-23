"""The generated catalog: a label header, then one line per node."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from secondbrain.nodes import Node

CATALOG_NAME = "_catalog.md"


def label_counts(nodes: list[Node]) -> list[tuple[str, int]]:
    counts = Counter(label for node in nodes for label in node.labels)
    return sorted(counts.items())


def header_line(nodes: list[Node]) -> str:
    counted = " ".join(f"{label}({count})" for label, count in label_counts(nodes))
    return f"# labels: {counted}" if counted else "# labels:"


def node_line(node: Node) -> str:
    labels = "".join(f"[{label}]" for label in node.labels)
    return f"{labels} {node.name}: {node.cue}"


def render(nodes: list[Node]) -> str:
    lines = [node_line(node) for node in sorted(nodes, key=lambda n: n.name)]
    return header_line(nodes) + "\n\n" + "".join(line + "\n" for line in lines)


def write_catalog(root: Path, nodes: list[Node]) -> Path:
    path = root / CATALOG_NAME
    path.write_text(render(nodes), encoding="utf-8")
    return path
