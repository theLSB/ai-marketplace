"""Node files of a brain: finding them and reading their frontmatter."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

FENCE = "---"
NAME_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")
LABEL_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*( [a-z0-9][a-z0-9-]*)?$")


@dataclass(frozen=True)
class Node:
    name: str
    labels: list[str]
    cue: str
    path: Path


@dataclass(frozen=True)
class Problem:
    path: Path
    reason: str


def node_files(root: Path) -> list[Path]:
    """Every node file directly under the root, by name. Files starting with `_` are not nodes."""
    return sorted(p for p in root.glob("*.md") if p.is_file() and not p.name.startswith("_"))


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """The `key: value` lines between the fences as a flat mapping; None without a fence."""
    if not text.startswith(FENCE):
        return None
    _, _, rest = text.partition(FENCE)
    body, sep, _ = rest.partition(f"\n{FENCE}")
    if not sep:
        return None
    header: dict[str, str] = {}
    for line in body.splitlines():
        key, sep, value = line.partition(":")
        if sep and key.strip():
            header[key.strip()] = value.strip()
    return header


def parse_labels(value: str) -> list[str]:
    """`[a, b]` or `a, b` as a list, stripped, empty items dropped."""
    inner = value.strip()
    if inner.startswith("[") and inner.endswith("]"):
        inner = inner[1:-1]
    return [item.strip() for item in inner.split(",") if item.strip()]


def read_node(path: Path) -> Node | Problem:
    name = path.stem
    if not NAME_PATTERN.match(name):
        return Problem(path, "name must be lower case letters, digits and hyphens")
    header = parse_frontmatter(path.read_text(encoding="utf-8"))
    if header is None:
        return Problem(path, "no frontmatter")
    if "labels" not in header:
        return Problem(path, "no labels field")
    labels = parse_labels(header["labels"])
    if not labels:
        return Problem(path, "labels list is empty")
    bad = [label for label in labels if not LABEL_PATTERN.match(label)]
    if bad:
        return Problem(path, f"label not lower case, one or two words: {bad[0]!r}")
    cue = header.get("cue", "")
    if not cue:
        return Problem(path, "no cue")
    return Node(name=name, labels=labels, cue=cue, path=path)


def read_nodes(root: Path) -> tuple[list[Node], list[Problem]]:
    nodes: list[Node] = []
    problems: list[Problem] = []
    for path in node_files(root):
        result = read_node(path)
        (nodes if isinstance(result, Node) else problems).append(result)
    return nodes, problems
