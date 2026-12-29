# claude-notify-config

Windows desktop notification when a Claude Code task finishes.

When a turn takes longer than 60 seconds, it pops a Windows Toast (`Claude Code / Task completed`) and optionally plays a sound.

## Requirements

- Windows 10/11
- Python 3 with tkinter

## Setup

1. Double-click `start_config.bat` to open the config tool.
2. Confirm **Settings file** points to your Claude Code `settings.json` (default `~/.claude/settings.json`) and click **Write**.
3. Restart Claude Code, or confirm the new hooks via `/hooks`.
4. Test: `python notify_desktop.py --test`

## Features

- `UserPromptSubmit` hook records when you send a message; `Stop` hook notifies only if the turn lasted at least `min_task_sec` seconds.
- State is tracked per Claude Code session, so multiple windows don't interfere.
- Editable toast title and text, optional sound (any `.wav`, or a built-in Windows sound).
- UI language: `zh` (default) or `en`, set via `language` in `config.json`.

## Files

- `notify_desktop.py` — hooks + config GUI (single file)
- `start_config.bat` — opens the config GUI
- `config.json` — local settings (created on first save, git-ignored)
- `state_local.json` — runtime state (auto-generated, git-ignored)

## Config (`config.json`)

| Key | Default | Description |
|-----|---------|-------------|
| `language` | `"zh"` | UI language: `"zh"` or `"en"` |
| `toast_title` | `"Claude Code"` | Toast title |
| `toast_body` | `"Task completed"` | Toast text |
| `sound_enabled` | `false` | Play a sound on completion |
| `sound_file` | `"Ring02.wav"` | Filename in `C:\Windows\Media` or full path to a `.wav` |
| `min_task_sec` | `60` | Minimum turn duration (seconds) to notify |
| `min_interval_sec` | `60` | Minimum seconds between notifications |
| `settings_path` | `~/.claude/settings.json` | Claude Code settings file the hooks are written to |

## License

No license is provided; all rights reserved by the author.
