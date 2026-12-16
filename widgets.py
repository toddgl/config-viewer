# ~/.config/share/config-viewer/widgets.py

from rich.markup import escape
from textual.app import ComposeResult
from textual.containers import Vertical, VerticalScroll
from textual.widgets import Input, Label, ListItem, ListView, Markdown
from scanner import ConfigRepo


class RepoItem(ListItem):
    """A single Git-tracked config entry with source badge and Git status."""

    def __init__(self, repo: ConfigRepo) -> None:
        super().__init__()
        self.repo = repo

    def compose(self) -> ComposeResult:
        readme_icon = "[green]  [/]" if self.repo.readme_path else "[dim]  [/]"
        tag = f"[dim]\\[{escape(self.repo.source_tag)}][/]"
        status_dot = "[yellow]●[/]" if self.repo.is_dirty else "[green]●[/]"
        branch = f"[cyan]{escape(self.repo.branch)}[/]"

        yield Label(
            f"{readme_icon} [bold]{escape(self.repo.name)}[/] {tag}\n"
            f"  {status_dot} {branch}",
            markup=True,
        )


class RepoList(ListView):
    """Scrollable list of filtered Git repositories."""

    def set_items(self, repos: list[ConfigRepo]) -> None:
        self.clear()
        for repo in repos:
            self.append(RepoItem(repo))


class Sidebar(Vertical):
    """Sidebar containing a live filter Input and the RepoList."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._all_repos: list[ConfigRepo] = []

    def compose(self) -> ComposeResult:
        yield Input(placeholder="/ Filter repos or [tags]...", id="filter-input")
        yield RepoList(id="repo-list")

    def load_repos(self, repos: list[ConfigRepo]) -> None:
        self._all_repos = repos
        query = self.query_one("#filter-input", Input).value
        self.apply_filter(query)

    def apply_filter(self, query: str) -> None:
        term = query.strip().lower()
        if not term:
            filtered = self._all_repos
        else:
            filtered = [
                r
                for r in self._all_repos
                if term in r.name.lower()
                or term in r.source_tag.lower()
                or term in r.branch.lower()
            ]
        self.query_one("#repo-list", RepoList).set_items(filtered)

    def on_input_changed(self, event: Input.Changed) -> None:
        if event.input.id == "filter-input":
            self.apply_filter(event.value)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Pressing Enter in the search box moves focus back to the repo list."""
        if event.input.id == "filter-input":
            self.query_one("#repo-list", RepoList).focus()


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
