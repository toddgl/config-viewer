# .config/share/config-viewer/scanner.py

from dataclasses import dataclass
from pathlib import Path
import subprocess
import tomllib

DEFAULT_CONFIG_PATH = Path.home() / ".config" / "config-viewer" / "config.toml"


@dataclass(frozen=True)
class ConfigRepo:
    name: str
    path: Path
    readme_path: Path | None
    source_tag: str
    branch: str
    is_dirty: bool


def load_config(config_path: Path = DEFAULT_CONFIG_PATH) -> tuple[list[dict], list[dict]]:
    """Load [[roots]] and [[repos]] from TOML, or return defaults."""
    if not config_path.is_file():
        return (
            [
                {"tag": "config", "path": "~/.config", "max_depth": 1},
                {"tag": "share", "path": "~/.local/share", "max_depth": 1},
            ],
            [
                {"tag": "git", "path": "~/git/docfiles"},
            ],
        )

    with config_path.open("rb") as f:
        data = tomllib.load(f)

    return data.get("roots", []), data.get("repos", [])


def find_git_configs(config_path: Path = DEFAULT_CONFIG_PATH) -> list[ConfigRepo]:
    """Discover Git repositories from configured roots and explicit repo paths."""
    roots, explicit_repos = load_config(config_path)
    repos: list[ConfigRepo] = []
    seen: set[Path] = set()

    def _add_repo(repo_dir: Path, tag: str) -> None:
        resolved = repo_dir.resolve()
        if resolved in seen or not (repo_dir / ".git").exists():
            return
        seen.add(resolved)
        branch, is_dirty = _get_git_status(repo_dir)
        repos.append(
            ConfigRepo(
                name=repo_dir.name,
                path=repo_dir,
                readme_path=_find_readme(repo_dir),
                source_tag=tag,
                branch=branch,
                is_dirty=is_dirty,
            )
        )

    # 1. Check explicit standalone repositories first
    for item in explicit_repos:
        raw_path = item.get("path")
        if raw_path:
            target = Path(raw_path).expanduser()
            if target.is_dir():
                _add_repo(target, item.get("tag", target.parent.name))

    # 2. Recursively scan root folders up to max_depth
    for item in roots:
        raw_path = item.get("path")
        if not raw_path:
            continue
        root = Path(raw_path).expanduser()
        if not root.is_dir():
            continue

        tag = item.get("tag", root.name)
        max_depth = int(item.get("max_depth", 1))
        _scan_tree(root, tag, current_depth=1, max_depth=max_depth, add_fn=_add_repo)

    return sorted(repos, key=lambda r: r.name.lower())


def _scan_tree(
    directory: Path,
    tag: str,
    current_depth: int,
    max_depth: int,
    add_fn,
) -> None:
    """Walk subdirectories up to max_depth, stopping descent once a .git repo is found."""
    if current_depth > max_depth:
        return

    try:
        entries = list(directory.iterdir())
    except PermissionError:
        return

    for entry in entries:
        if not entry.is_dir() or entry.name.startswith("."):
            continue
        if (entry / ".git").exists():
            add_fn(entry, tag)
        elif current_depth < max_depth:
            _scan_tree(entry, tag, current_depth + 1, max_depth, add_fn)


def _get_git_status(repo_dir: Path) -> tuple[str, bool]:
    """Return (branch_name, is_dirty) using a single git status call."""
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_dir), "status", "--porcelain", "-b"],
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ("unknown", False)

    if result.returncode != 0 or not result.stdout:
        return ("unknown", False)

    lines = result.stdout.splitlines()
    header = lines[0]
    branch = "detached"

    if header.startswith("## "):
        branch_part = header[3:].split("...")[0]
        if branch_part.startswith("No commits yet on "):
            branch = branch_part.removeprefix("No commits yet on ")
        elif not branch_part.startswith("HEAD (no branch)"):
            branch = branch_part

    return (branch, len(lines) > 1)


def _find_readme(repo_dir: Path) -> Path | None:
    """Locate README.md (case-insensitive) in the repository root."""
    for name in ("README.md", "readme.md", "Readme.md"):
        candidate = repo_dir / name
        if candidate.is_file():
            return candidate
    return None
