#!/usr/bin/env python
# .config/share/config-viewer/main.py

from pathlib import Path
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header, Input, ListView

from scanner import DEFAULT_CONFIG_PATH, find_git_configs
from widgets import ReadmeViewer, RepoItem, RepoList, Sidebar

STARTER_TOML = """# ~/.config/config-viewer/config.toml

[[roots]]
tag = "config"
path = "~/.config"
max_depth = 1

[[roots]]
tag = "share"
path = "~/.local/share"
max_depth = 1

[[roots]]
tag = "bin"
path = "~/Documents/Bin"
max_depth = 3

[[repos]]
tag = "git"
path = "~/git/docfiles"
"""


class ConfigReadmeApp(App[Path | None]):
    TITLE = "Config README Viewer"
    CSS_PATH = "styles.tcss"

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("escape", "escape_action", "Back/Quit", show=False),
        Binding("/", "focus_search", "Filter"),
        Binding("j", "cursor_down", "Down", show=False),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("e", "edit_repo", "Edit Repo"),
        Binding("c", "edit_config_toml", "Edit Config"),
        Binding("r", "reload", "Reload"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield Sidebar(id="sidebar")
        yield ReadmeViewer(id="viewer")
        yield Footer()

    def on_mount(self) -> None:
        self.action_reload()

    def action_reload(self) -> None:
        repos = find_git_configs()
        sidebar = self.query_one("#sidebar", Sidebar)
        sidebar.load_repos(repos)
        self.query_one("#repo-list", RepoList).focus()

    def action_focus_search(self) -> None:
        self.query_one("#filter-input", Input).focus()

    def action_escape_action(self) -> None:
        search_input = self.query_one("#filter-input", Input)
        if search_input.has_focus:
            search_input.value = ""
            self.query_one("#repo-list", RepoList).focus()
        else:
            self.exit(None)

    def action_cursor_down(self) -> None:
        self.query_one("#repo-list", RepoList).action_cursor_down()

    def action_cursor_up(self) -> None:
        self.query_one("#repo-list", RepoList).action_cursor_up()

    def action_edit_repo(self) -> None:
        repo_list = self.query_one("#repo-list", RepoList)
        if isinstance(repo_list.highlighted_child, RepoItem):
            self.exit(repo_list.highlighted_child.repo.path)

    def action_edit_config_toml(self) -> None:
        """Create config.toml if missing, then exit to open it in Neovim."""
        if not DEFAULT_CONFIG_PATH.exists():
            DEFAULT_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            DEFAULT_CONFIG_PATH.write_text(STARTER_TOML, encoding="utf-8")
        self.exit(DEFAULT_CONFIG_PATH)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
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
