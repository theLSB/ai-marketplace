from pathlib import Path

import pytest

from secondbrain.nodes import Node, Problem, node_files, parse_labels, read_node, read_nodes

GOOD = """---
labels: [conan, docker]
cue: Conan-built tool fails with GLIBCXX not found
---

Body text.

[[docker]] — cache mounted here
"""


def write(root: Path, name: str, text: str) -> Path:
    path = root / name
    path.write_text(text, encoding="utf-8")
    return path


def test_reads_name_labels_and_cue_from_a_node(tmp_path):
    path = write(tmp_path, "conan-docker-cache.md", GOOD)

    node = read_node(path)

    assert node == Node(name="conan-docker-cache", labels=["conan", "docker"], cue="Conan-built tool fails with GLIBCXX not found", path=path)


def test_labels_accept_a_bare_comma_list():
    assert parse_labels("conan, docker") == ["conan", "docker"]


def test_labels_accept_a_flow_list_with_odd_spacing():
    assert parse_labels("[ conan ,docker ]") == ["conan", "docker"]


def test_labels_keep_a_two_word_label():
    assert parse_labels("[cross compile, qt]") == ["cross compile", "qt"]


def test_a_file_without_frontmatter_is_a_problem(tmp_path):
    path = write(tmp_path, "plain.md", "Just text.\n")

    result = read_node(path)

    assert isinstance(result, Problem)
    assert result.path == path
    assert "frontmatter" in result.reason


def test_a_missing_cue_is_a_problem(tmp_path):
    path = write(tmp_path, "no-cue.md", "---\nlabels: [a]\n---\nbody\n")

    result = read_node(path)

    assert isinstance(result, Problem)
    assert "cue" in result.reason


def test_a_missing_labels_field_is_a_problem(tmp_path):
    path = write(tmp_path, "no-labels.md", "---\ncue: when x\n---\nbody\n")

    result = read_node(path)

    assert isinstance(result, Problem)
    assert "labels" in result.reason


def test_an_empty_labels_list_is_a_problem(tmp_path):
    path = write(tmp_path, "empty-labels.md", "---\nlabels: []\ncue: when x\n---\nbody\n")

    result = read_node(path)

    assert isinstance(result, Problem)
    assert "labels" in result.reason


@pytest.mark.parametrize("name", ["Has-Caps.md", "has_underscore.md", "-leading-dash.md", "with space.md"])
def test_a_bad_file_name_is_a_problem(tmp_path, name):
    path = write(tmp_path, name, GOOD)

    result = read_node(path)

    assert isinstance(result, Problem)
    assert "name" in result.reason


def test_an_upper_case_label_is_a_problem(tmp_path):
    path = write(tmp_path, "mixed.md", "---\nlabels: [Conan]\ncue: when x\n---\nbody\n")

    result = read_node(path)

    assert isinstance(result, Problem)
    assert "label" in result.reason


def test_node_files_skips_underscore_prefixed_and_non_markdown(tmp_path):
    write(tmp_path, "b-node.md", GOOD)
    write(tmp_path, "a-node.md", GOOD)
    write(tmp_path, "_catalog.md", "# labels:\n")
    write(tmp_path, "notes.txt", "x")
    (tmp_path / "sub").mkdir()
    write(tmp_path / "sub", "deep.md", GOOD)

    assert [p.name for p in node_files(tmp_path)] == ["a-node.md", "b-node.md"]


def test_read_nodes_separates_good_from_broken(tmp_path):
    write(tmp_path, "good.md", GOOD)
    write(tmp_path, "broken.md", "no frontmatter\n")

    nodes, problems = read_nodes(tmp_path)

    assert [n.name for n in nodes] == ["good"]
    assert [p.path.name for p in problems] == ["broken.md"]
