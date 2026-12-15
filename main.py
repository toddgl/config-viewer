#!/usr/bin/env python
# .config/share/config-viewer/main.py

#!/usr/bin/env python3
from pathlib import Path
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header, ListView

from scanner import find_git_configs
from widgets import ReadmeViewer, RepoItem, RepoList


class ConfigReadmeApp(App[Path | None]):
    TITLE = "Config README Viewer"
    CSS_PATH = "styles.tcss"

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("escape", "quit", "Quit", show=False),
        Binding("j", "cursor_down", "Down", show=False),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("e", "edit_config", "Edit in Neovim"),
        Binding("r", "reload", "Reload"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield RepoList(id="sidebar")
        yield ReadmeViewer(id="viewer")
        yield Footer()

    def on_mount(self) -> None:
        self.action_reload()

    def action_reload(self) -> None:
        repos = find_git_configs()
        repo_list = self.query_one("#sidebar", RepoList)
        repo_list.load_repos(repos)
        repo_list.focus()

    def action_cursor_down(self) -> None:
        self.query_one("#sidebar", RepoList).action_cursor_down()

    def action_cursor_up(self) -> None:
        self.query_one("#sidebar", RepoList).action_cursor_up()

    def action_edit_config(self) -> None:
        """Exit the TUI and print the selected repo path for the wrapper script."""
        repo_list = self.query_one("#sidebar", RepoList)
        if isinstance(repo_list.highlighted_child, RepoItem):
            self.exit(repo_list.highlighted_child.repo.path)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        """Triggered when pressing Enter on an item in the ListView."""
        if isinstance(event.item, RepoItem):
            self.exit(event.item.repo.path)

    async def on_list_view_highlighted(self, event: ListView.Highlighted) -> None:
        if isinstance(event.item, RepoItem):
            viewer = self.query_one("#viewer", ReadmeViewer)
            await viewer.show_repo(event.item.repo)


if __name__ == "__main__":
    import sys

    selected_path = ConfigReadmeApp().run()
    if selected_path:
        if len(sys.argv) > 1:
            Path(sys.argv[1]).write_text(str(selected_path), encoding="utf-8")
        else:
            print(selected_path)
