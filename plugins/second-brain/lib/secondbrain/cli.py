"""The `brain` command: init, catalog, header, check."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

from secondbrain.catalog import CATALOG_NAME, header_line, write_catalog
from secondbrain.nodes import read_nodes

ENV_VAR = "SECOND_BRAIN_DIR"
DEFAULT_DIRNAME = "second-brain"

RULE = """\
When a label matches the task at hand, run: grep -F '[label]' {catalog}
and read the nodes whose cue fits. For an error string or file name: grep -l '<text>' {root}/*.md
To add or update a node, use the brain skill."""

MISSING = """\
No second brain at {root}. Run `brain init` to create one, or set {env_var} to an existing one.
To add a node, use the brain skill."""


def resolve_root(dir_arg: str | None, env: Mapping[str, str]) -> Path:
    if dir_arg:
        return Path(dir_arg)
    if env.get(ENV_VAR):
        return Path(env[ENV_VAR])
    home = env.get("HOME") or str(Path.home())
    return Path(home) / DEFAULT_DIRNAME


def foreign_entries(root: Path) -> list[str]:
    """Entries that keep a directory from being used as a brain: anything but nodes and dotfiles."""
    if (root / CATALOG_NAME).exists():
        return []
    return sorted(p.name for p in root.iterdir() if not (p.name.startswith(".") or (p.suffix == ".md" and p.is_file())))


def cmd_init(root: Path) -> int:
    root.mkdir(parents=True, exist_ok=True)
    foreign = foreign_entries(root)
    if foreign:
        print(f"{root} holds files that are not nodes: {', '.join(foreign)}", file=sys.stderr)
        return 1
    if not (root / ".git").is_dir():
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    gitignore = root / ".gitignore"
    ignored = gitignore.read_text(encoding="utf-8").split() if gitignore.exists() else []
    if CATALOG_NAME not in ignored:
        with gitignore.open("a", encoding="utf-8") as f:
            f.write(f"{CATALOG_NAME}\n")
    nodes, _ = read_nodes(root)
    write_catalog(root, nodes)
    print(f"Second brain ready at {root} ({len(nodes)} nodes). The repository has no remote yet.")
    return 0


def cmd_catalog(root: Path) -> int:
    if not root.is_dir():
        print(f"No second brain at {root}", file=sys.stderr)
        return 2
    nodes, _ = read_nodes(root)
    path = write_catalog(root, nodes)
    labels = {label for node in nodes for label in node.labels}
    print(f"{path}: {len(nodes)} node{'s' if len(nodes) != 1 else ''}, {len(labels)} label{'s' if len(labels) != 1 else ''}")
    return 0


def cmd_header(root: Path) -> int:
    if not root.is_dir():
        print(MISSING.format(root=root, env_var=ENV_VAR))
        return 0
    nodes, _ = read_nodes(root)
    write_catalog(root, nodes)
    labels = header_line(nodes).removeprefix("# labels:").strip()
    print(f"Second brain at {root}. Labels: {labels}")
    print(RULE.format(catalog=root / CATALOG_NAME, root=root))
    return 0


def cmd_check(root: Path) -> int:
    if not root.is_dir():
        print(f"No second brain at {root}", file=sys.stderr)
        return 2
    _, problems = read_nodes(root)
    for problem in problems:
        print(f"{problem.path.name}: {problem.reason}")
    return 1 if problems else 0


COMMANDS = {
    "init": (cmd_init, "create the brain directory as a git repository"),
    "catalog": (cmd_catalog, "regenerate the catalog"),
    "header": (cmd_header, "regenerate the catalog and print the session header"),
    "check": (cmd_check, "list nodes the catalog cannot read"),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="brain")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name, (_, help_text) in COMMANDS.items():
        sub = subparsers.add_parser(name, help=help_text)
        sub.add_argument("--dir", help=f"the brain root; default ${ENV_VAR}, then ~/{DEFAULT_DIRNAME}")
    args = parser.parse_args(argv)
    root = resolve_root(args.dir, os.environ)
    return COMMANDS[args.command][0](root)
