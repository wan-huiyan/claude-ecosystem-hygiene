# What each switch removes

Output of `python3 scripts/check_isolation.py`, run on 2026-12-23. The setup is throwaway and
made of marker strings; a local server stands in for the API. `sent` means the marker was in a
request. It shows what reaches the model, not whether the model does better without it.

claude 2.1.339 (Claude Code)

| mode | user CLAUDE.md | file it imports | user skill | auto memory | project CLAUDE.md | SessionStart hook |
|---|---|---|---|---|---|---|
| full setup | sent | sent | sent | sent | sent | ran |
| empty CLAUDE_CONFIG_DIR | - | - | - | - | sent | - |
| --safe-mode | - | - | - | - | - | - |
| --bare | - | - | - | - | - | - |
