# .config/share/config-viewer/scanner.py

from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class ConfigRepo:
    name: str
    path: Path
    readme_path: Path | None

def find_git_configs(
    base_dirs: list[Path] | None = None,
    extra_repos: list[Path] | None = None,
) -> list[ConfigRepo]:
    """Scan base directories for Git-tracked subdirs, plus any explicit extra repo paths."""
    search_roots = base_dirs or [Path.home() / ".config"]
    extras = extra_repos or [Path.home() / ".local" / "share" / "config-viewer"]

    candidates: list[Path] = []

    for root in search_roots:
        if root.is_dir():
            candidates.extend(entry for entry in root.iterdir() if entry.is_dir())

    for repo_path in extras:
        if repo_path.is_dir() and repo_path not in candidates:
            candidates.append(repo_path)

    repos: list[ConfigRepo] = []
    for entry in sorted(candidates, key=lambda p: p.name.lower()):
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
