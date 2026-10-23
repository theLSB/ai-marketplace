from pathlib import Path

import pytest

from secondbrain.cli import main, resolve_root

GOOD = "---\nlabels: [conan, docker]\ncue: GLIBCXX not found\n---\nbody\n"


def brain(tmp_path: Path, nodes: dict[str, str] | None = None) -> Path:
    root = tmp_path / "brain"
    root.mkdir()
    for name, text in (nodes or {}).items():
        (root / f"{name}.md").write_text(text, encoding="utf-8")
    return root


def test_root_prefers_the_dir_argument_over_the_environment(tmp_path):
    assert resolve_root("/from/arg", {"SECOND_BRAIN_DIR": "/from/env"}) == Path("/from/arg")


def test_root_falls_back_to_the_environment(tmp_path):
    assert resolve_root(None, {"SECOND_BRAIN_DIR": "/from/env"}) == Path("/from/env")


def test_root_defaults_to_second_brain_in_home():
    assert resolve_root(None, {"HOME": "/home/me"}) == Path("/home/me/second-brain")


def test_init_creates_a_git_repo_with_an_ignored_empty_catalog(tmp_path, capsys):
    root = tmp_path / "brain"

    assert main(["init", "--dir", str(root)]) == 0

    assert (root / ".git").is_dir()
    assert "_catalog.md" in (root / ".gitignore").read_text(encoding="utf-8").split()
    assert (root / "_catalog.md").read_text(encoding="utf-8") == "# labels:\n\n"
    assert str(root) in capsys.readouterr().out


def test_init_leaves_an_existing_brain_alone(tmp_path):
    root = brain(tmp_path, {"a-node": GOOD})
    (root / "_catalog.md").write_text("stale\n", encoding="utf-8")

    assert main(["init", "--dir", str(root)]) == 0

    assert (root / "a-node.md").read_text(encoding="utf-8") == GOOD
    assert (root / ".git").is_dir()


def test_init_refuses_a_directory_holding_other_files(tmp_path, capsys):
    root = tmp_path / "brain"
    root.mkdir()
    (root / "photo.png").write_bytes(b"x")

    assert main(["init", "--dir", str(root)]) == 1

    assert "photo.png" in capsys.readouterr().err
    assert not (root / ".git").exists()


def test_catalog_writes_the_file_and_reports_counts(tmp_path, capsys):
    root = brain(tmp_path, {"a-node": GOOD, "b-node": GOOD})

    assert main(["catalog", "--dir", str(root)]) == 0

    assert (root / "_catalog.md").read_text(encoding="utf-8") == (
        "# labels: conan(2) docker(2)\n\n[conan][docker] a-node: GLIBCXX not found\n[conan][docker] b-node: GLIBCXX not found\n"
    )
    out = capsys.readouterr().out
    assert str(root / "_catalog.md") in out
    assert "2 nodes, 2 labels" in out


def test_catalog_counts_only_readable_nodes(tmp_path, capsys):
    root = brain(tmp_path)
    (root / "good-node.md").write_text(GOOD, encoding="utf-8")
    (root / "broken.md").write_text("no frontmatter\n", encoding="utf-8")

    assert main(["catalog", "--dir", str(root)]) == 0

    assert (root / "_catalog.md").read_text(encoding="utf-8") == "# labels: conan(1) docker(1)\n\n[conan][docker] good-node: GLIBCXX not found\n"
    assert "1 node" in capsys.readouterr().out


def test_catalog_fails_when_the_root_is_missing(tmp_path, capsys):
    assert main(["catalog", "--dir", str(tmp_path / "nowhere")]) == 2
    assert "nowhere" in capsys.readouterr().err


def test_header_regenerates_the_catalog_and_prints_the_rule(tmp_path, capsys):
    root = brain(tmp_path)
    (root / "good-node.md").write_text(GOOD, encoding="utf-8")

    assert main(["header", "--dir", str(root)]) == 0

    out = capsys.readouterr().out
    assert out.splitlines()[0] == f"Second brain at {root}. Labels: conan(1) docker(1)"
    assert f"grep -F '[label]' {root}/_catalog.md" in out
    assert "brain skill" in out
    assert (root / "_catalog.md").exists()


def test_header_points_at_init_when_the_root_is_missing(tmp_path, capsys):
    root = tmp_path / "nowhere"

    assert main(["header", "--dir", str(root)]) == 0

    out = capsys.readouterr().out
    assert out.startswith(f"No second brain at {root}.")
    assert "brain init" in out


def test_check_is_quiet_and_green_on_a_clean_brain(tmp_path, capsys):
    root = brain(tmp_path)
    (root / "good-node.md").write_text(GOOD, encoding="utf-8")

    assert main(["check", "--dir", str(root)]) == 0

    assert capsys.readouterr().out == ""


def test_check_names_each_broken_node_and_fails(tmp_path, capsys):
    root = brain(tmp_path)
    (root / "broken.md").write_text("no frontmatter\n", encoding="utf-8")
    (root / "Bad-Name.md").write_text(GOOD, encoding="utf-8")

    assert main(["check", "--dir", str(root)]) == 1

    out = capsys.readouterr().out
    assert "broken.md: no frontmatter" in out
    assert "Bad-Name.md: name" in out


def test_commands_read_the_root_from_the_environment(tmp_path, monkeypatch, capsys):
    root = brain(tmp_path)
    (root / "good-node.md").write_text(GOOD, encoding="utf-8")
    monkeypatch.setenv("SECOND_BRAIN_DIR", str(root))

    assert main(["catalog"]) == 0

    assert (root / "_catalog.md").exists()
