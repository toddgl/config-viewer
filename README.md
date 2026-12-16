# Config-viewer

This is a tui avaiable on the sway desktop using the ```$Mod+shift+r``` keystroke sequence.

The system searches through the following home path directories:
- .config
- .local/share
- Documents/Bin

### Display

The system shows the README.md file of the git repositories and includes the following on the git status using ```subprocess.run with git status --porcelain -b gives both the current branch and working-tree state in a single fast Git call per repo.```:
- Git status at a glance: Each item shows a green dot (●) when clean or a yellow dot (●) when uncommitted/untracked changes exist, alongside the active branch name (main, master, etc.).
- Live refresh: Pressing r in the TUI re-runs find_git_configs(), updating all dirty/clean states immediately.


