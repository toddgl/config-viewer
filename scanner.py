# .config/share/config-viewer/scanner.py

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ConfigRepo:
    name: str
    path: Path
    readme_path: Path | None


def find_git_configs(base_dir: Path | None = None) -> list[ConfigRepo]:
    """Scan ~/.config for subdirectories containing a .git folder or file."""
    config_root = base_dir or (Path.home() / ".config")
    if not config_root.is_dir():
        return []

    repos: list[ConfigRepo] = []
    for entry in sorted(config_root.iterdir(), key=lambda p: p.name.lower()):
        if not entry.is_dir():
            continue

        # Check .exists() rather than .is_dir() to support git submodules/worktrees
        if (entry / ".git").exists():
            readme = _find_readme(entry)
            repos.append(ConfigRepo(name=entry.name, path=entry, readme_path=readme))

    return repos


def _find_readme(repo_dir: Path) -> Path | None:
    """Locate README.md (case-insensitive) in the repository root."""
    for name in ("README.md", "readme.md", "Readme.md"):
        candidate = repo_dir / name
        if candidate.is_file():
            return candidate
    return None
