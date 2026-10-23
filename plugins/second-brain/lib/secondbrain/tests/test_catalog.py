from pathlib import Path

from secondbrain.catalog import CATALOG_NAME, header_line, node_line, render, write_catalog
from secondbrain.nodes import Node


def node(name: str, labels: list[str], cue: str = "when it matters") -> Node:
    return Node(name=name, labels=labels, cue=cue, path=Path(f"/brain/{name}.md"))


def test_header_counts_each_label_sorted_by_label():
    nodes = [node("x", ["docker", "conan"]), node("y", ["conan", "clion"])]

    assert header_line(nodes) == "# labels: clion(1) conan(2) docker(1)"


def test_header_with_no_nodes_is_the_bare_prefix():
    assert header_line([]) == "# labels:"


def test_node_line_puts_labels_in_brackets_then_name_then_cue():
    line = node_line(node("conan-docker-cache", ["conan", "docker"], "GLIBCXX not found"))

    assert line == "[conan][docker] conan-docker-cache: GLIBCXX not found"


def test_render_sorts_node_lines_by_name_after_a_blank_line():
    nodes = [node("b-node", ["x"], "cue b"), node("a-node", ["x"], "cue a")]

    assert render(nodes) == "# labels: x(2)\n\n[x] a-node: cue a\n[x] b-node: cue b\n"


def test_write_catalog_puts_the_file_at_the_root(tmp_path):
    path = write_catalog(tmp_path, [node("a-node", ["x"], "cue a")])

    assert path == tmp_path / CATALOG_NAME
    assert path.read_text(encoding="utf-8") == "# labels: x(1)\n\n[x] a-node: cue a\n"
