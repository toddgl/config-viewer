# ~/.config/share/config-viewer/widgets.py

from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.widgets import Label, ListItem, ListView, Markdown
from scanner import ConfigRepo


class RepoItem(ListItem):
    """A single Git-tracked config entry in the sidebar."""

    def __init__(self, repo: ConfigRepo) -> None:
        super().__init__()
        self.repo = repo

    def compose(self) -> ComposeResult:
        indicator = "  " if self.repo.readme_path else "  "
        yield Label(f"{indicator} {self.repo.name}")


class RepoList(ListView):
    """Sidebar list of discovered Git repositories."""

    def load_repos(self, repos: list[ConfigRepo]) -> None:
        self.clear()
        for repo in repos:
            self.append(RepoItem(repo))


class ReadmeViewer(VerticalScroll):
    """Scrollable Markdown pane for displaying the selected README.md."""

    def compose(self) -> ComposeResult:
        yield Markdown("*Select a configuration directory to view its README.md*")

    async def show_repo(self, repo: ConfigRepo) -> None:
        md_widget = self.query_one(Markdown)
        if repo.readme_path and repo.readme_path.is_file():
            content = repo.readme_path.read_text(encoding="utf-8", errors="replace")
            await md_widget.update(content)
        else:
            await md_widget.update(
                f"# {repo.name}\n\n*No `README.md` found in `{repo.path}`.*"
            )
        self.scroll_home(animate=False)

