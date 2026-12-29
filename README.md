# claude-notify-config

[English](#english) | [中文](#中文)

## English

Windows desktop notification when a Claude Code task finishes. When a turn takes longer than 60 seconds, it pops a Windows Toast (`Claude Code / Task completed`) and optionally plays a sound.

### Download (no Python needed)

Download `claude-notify-config.exe` from [Releases](https://github.com/menhera21/claude-notify-config/releases), put it in a folder and double-click it to open the config tool. Click **Write** to install the hooks. `config.json` is created next to the exe.

### Run from source

Requirements: Windows 10/11, Python 3 with tkinter.

1. Double-click `start_config.bat` to open the config tool.
2. Confirm **Settings file** points to your Claude Code `settings.json` (default `~/.claude/settings.json`) and click **Write**.
3. Restart Claude Code, or confirm the new hooks via `/hooks`.
4. Test: `python notify_desktop.py --test`

### Features

- `UserPromptSubmit` hook records when you send a message; `Stop` hook notifies only if the turn lasted at least `min_task_sec` seconds.
- State is tracked per Claude Code session, so multiple windows don't interfere.
- Editable toast title and text, optional sound (any `.wav`, or a built-in Windows sound).
- UI language: `en` or `zh` (default), set via `language` in `config.json`.

### Files

- `claude-notify-config.exe` — standalone build (from Releases, no Python needed)
- `notify_desktop.py` — hooks + config GUI (single file)
- `start_config.bat` — opens the config GUI (source version)
- `config.json` — local settings (created on first save, git-ignored)
- `state_local.json` — runtime state (auto-generated, git-ignored)

### Config (`config.json`)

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

## 中文

Claude Code 任务跑完后在 Windows 桌面弹通知。当一轮任务耗时超过 60 秒时，弹出 Windows Toast（`Claude Code / Task completed`），可选附带铃声。

### 下载即用（无需 Python）

到 [Releases](https://github.com/menhera21/claude-notify-config/releases) 下载 `claude-notify-config.exe`，放到任意文件夹双击即可打开配置界面，点「写入」完成钩子配置。`config.json` 会生成在 exe 同目录。

### 从源码运行

环境要求：Windows 10/11，Python 3（带 tkinter）。

1. 双击 `start_config.bat` 打开配置工具。
2. 确认「设置文件」指向你的 Claude Code `settings.json`（默认 `~/.claude/settings.json`），点「写入」。
3. 重启 Claude Code，或在 Claude Code 里通过 `/hooks` 确认新钩子。
4. 测试：`python notify_desktop.py --test`

### 功能

- `UserPromptSubmit` 钩子记录发消息的时间；`Stop` 钩子在整轮耗时达到 `min_task_sec` 秒时才通知。
- 状态按 Claude Code 会话分开记录，多个窗口互不干扰。
- 弹窗标题、内容可编辑；可选铃声（任意 `.wav` 或系统自带声音）。
- 界面语言：`zh`（默认）或 `en`，在 `config.json` 的 `language` 里设置。

### 文件

- `claude-notify-config.exe` — 独立可执行版（在 Releases 下载，无需 Python）
- `notify_desktop.py` — 钩子 + 配置界面（单文件）
- `start_config.bat` — 打开配置界面（源码版）
- `config.json` — 本地配置（首次保存时生成，已 git 忽略）
- `state_local.json` — 运行时状态（自动生成，已 git 忽略）

### 配置项（`config.json`）

| 键 | 默认值 | 说明 |
|----|--------|------|
| `language` | `"zh"` | 界面语言：`"zh"` 或 `"en"` |
| `toast_title` | `"Claude Code"` | 弹窗标题 |
| `toast_body` | `"Task completed"` | 弹窗内容 |
| `sound_enabled` | `false` | 是否启用铃声 |
| `sound_file` | `"Ring02.wav"` | `C:\Windows\Media` 里的文件名，或任意 `.wav` 的完整路径 |
| `min_task_sec` | `60` | 触发通知的最小耗时（秒） |
| `min_interval_sec` | `60` | 两次通知的最小间隔（秒） |
| `settings_path` | `~/.claude/settings.json` | 钩子写入的 Claude Code 设置文件路径 |

## License

No license is provided; all rights reserved by the author.
