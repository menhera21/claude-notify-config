"""Claude Code task-completed notification (hook script + config GUI in one file)

Hook usage:
  notify_desktop.py --mark     # UserPromptSubmit: record prompt timestamp
  notify_desktop.py --notify   # Stop: notify if the turn lasted >= min_task_sec
Config GUI:
  start_config.bat (runs notify_desktop.py --config)
Manual test:
  notify_desktop.py --test

Language: set "language" in config.json to "zh" (default) or "en".
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import time
from xml.sax.saxutils import escape

FROZEN = getattr(sys, "frozen", False)  # True when packaged as a single .exe
BASE_DIR = os.path.dirname(os.path.abspath(sys.executable if FROZEN else __file__))
SCRIPT_PATH = os.path.abspath(sys.executable if FROZEN else __file__)
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
STATE_PATH = os.path.join(BASE_DIR, "state_local.json")
MEDIA_DIR = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Media")

APP_ID = r"{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe"
APP_NAME = "Claude Code"
NOTIFY_TEXT = "Task completed"
DEFAULT_SOUND = "Ring02.wav"
DEFAULT_SETTINGS_PATH = os.path.join(os.path.expanduser("~"), ".claude", "settings.json")

DEFAULTS = {
    "language": "zh",
    "toast_title": APP_NAME,
    "toast_body": NOTIFY_TEXT,
    "sound_enabled": False,
    "sound_file": DEFAULT_SOUND,
    "min_task_sec": 60,
    "settings_path": DEFAULT_SETTINGS_PATH,
}

TEXTS = {
    "en": {
        "win_title": "Claude Code Notification",
        "hooks_frame": "Claude Code hooks",
        "settings_file": "Settings file",
        "browse": "Browse...",
        "write_hooks": "Write",
        "write_failed": "Write failed",
        "done_title": "Done",
        "done_msg": "Hooks written.\nRestart Claude Code or confirm via /hooks to take effect.",
        "notif_frame": "Notification",
        "enable_sound": "Enable sound",
        "toast_title": "Toast title",
        "toast_text": "Toast text",
        "sound_file": "Sound file",
        "min_task_sec": "Min time (s)",
        "min_task_invalid": "Min time must be a non-negative integer",
        "preview": "Preview",
        "save": "Save",
        "saved": "Saved",
        "save_failed_fmt": "Save failed: {err}",
        "sound_not_found": "Sound file not found",
        "save_failed_not_found": "Save failed: sound file not found",
        "select_file": "Select file",
        "file_json": "JSON",
        "file_all": "All files",
        "file_wav": "WAV audio",
        "default_toast_body": "Task completed",
    },
    "zh": {
        "win_title": "Claude Code 通知配置",
        "hooks_frame": "Claude Code 钩子",
        "settings_file": "设置文件",
        "browse": "浏览...",
        "write_hooks": "写入",
        "write_failed": "写入失败",
        "done_title": "完成",
        "done_msg": "钩子已写入。\n重启 Claude Code 或在 /hooks 里确认后生效。",
        "notif_frame": "通知",
        "enable_sound": "启用铃声",
        "toast_title": "弹窗标题",
        "toast_text": "弹窗内容",
        "sound_file": "铃声文件",
        "min_task_sec": "最短耗时(秒)",
        "min_task_invalid": "最短耗时必须是非负整数",
        "preview": "试听",
        "save": "保存",
        "saved": "已保存",
        "save_failed_fmt": "保存失败: {err}",
        "sound_not_found": "铃声文件不存在",
        "save_failed_not_found": "保存失败: 铃声文件不存在",
        "select_file": "选择文件",
        "file_json": "JSON",
        "file_all": "所有文件",
        "file_wav": "WAV 音频",
        "default_toast_body": "任务完成",
    },
}


def texts(cfg):
    lang = str(cfg.get("language", "zh")).lower()
    return TEXTS["zh"] if lang.startswith("zh") else TEXTS["en"]


# ---------------- Config / state ----------------

def load_config():
    cfg = dict(DEFAULTS)
    file_cfg = {}
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            file_cfg = json.load(f)
        cfg.update(file_cfg)
    except Exception:
        pass
    if not file_cfg.get("toast_body"):
        cfg["toast_body"] = texts(cfg)["default_toast_body"]
    return cfg


def save_config(cfg):
    keep = {k: cfg.get(k, v) for k, v in DEFAULTS.items()}
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(keep, f, ensure_ascii=False, indent=2)


def load_state():
    try:
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            sessions = json.load(f).get("sessions")
            if isinstance(sessions, dict):
                return sessions
    except Exception:
        pass
    return {}


def save_state(sessions):
    try:
        with open(STATE_PATH, "w", encoding="utf-8") as f:
            json.dump({"sessions": sessions}, f)
    except Exception:
        pass


def session_id():
    """Hooks pass JSON on stdin (session_id etc.); returns default when run manually."""
    try:
        if sys.stdin and not sys.stdin.isatty():
            raw = sys.stdin.read()
            if raw.strip():
                return str(json.loads(raw).get("session_id") or "default")
    except Exception:
        pass
    return "default"


def sound_abs_path(cfg):
    path = cfg.get("sound_file") or DEFAULT_SOUND
    return path if os.path.isabs(path) else os.path.join(MEDIA_DIR, path)


# ---------------- Notification ----------------

def show_toast(title, body):
    toast_xml = (
        '<toast duration="short"><visual><binding template="ToastText02">'
        f'<text id="1">{escape(title)}</text><text id="2">{escape(body)}</text>'
        '</binding></visual><audio silent="true"/></toast>'
    )
    xml_b64 = base64.b64encode(toast_xml.encode("utf-8")).decode("ascii")
    ps = (
        "$ErrorActionPreference = 'Stop'\n"
        f"$id = '{APP_ID}'\n"
        "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, "
        "ContentType = WindowsRuntime] | Out-Null\n"
        "[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, "
        "ContentType = WindowsRuntime] | Out-Null\n"
        "$xml = New-Object Windows.Data.Xml.Dom.XmlDocument\n"
        f"$xml.LoadXml([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('{xml_b64}')))\n"
        "$toast = [Windows.UI.Notifications.ToastNotification]::new($xml)\n"
        "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($id).Show($toast)\n"
    )
    encoded = base64.b64encode(ps.encode("utf-16-le")).decode("ascii")
    kwargs = {"creationflags": 0x08000000} if os.name == "nt" else {}  # CREATE_NO_WINDOW
    r = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden",
         "-EncodedCommand", encoded],
        capture_output=True, text=True, timeout=15, **kwargs,
    )
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout or "").strip() or f"exit {r.returncode}")


def play_ring():
    cfg = load_config()
    if not cfg.get("sound_enabled"):
        return
    path = sound_abs_path(cfg)
    if not os.path.exists(path):
        return
    try:
        import winsound
        winsound.PlaySound(path, winsound.SND_FILENAME)
    except Exception:
        pass


def launch_ring():
    """Play the ring sound in a detached process so the hook returns immediately."""
    if not load_config().get("sound_enabled"):
        return
    if FROZEN:
        cmd = [sys.executable, "--ring"]
    else:
        pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        exe = pythonw if os.path.exists(pythonw) else sys.executable
        cmd = [exe, SCRIPT_PATH, "--ring"]
    subprocess.Popen(
        cmd,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        creationflags=0x00000008 | 0x08000000, close_fds=True,  # DETACHED | NO_WINDOW
    )


def notify():
    cfg = load_config()
    try:
        show_toast(cfg.get("toast_title") or APP_NAME, cfg.get("toast_body") or NOTIFY_TEXT)
    except Exception:
        pass
    try:
        launch_ring()
    except Exception:
        pass


def cmd_mark():
    sid = session_id()
    sessions = load_state()
    sessions.setdefault(sid, {})["user_prompt_ts"] = time.time()
    save_state(sessions)


def cmd_notify():
    sid = session_id()
    cfg = load_config()
    sessions = load_state()
    now = time.time()
    s = sessions.get(sid)
    if not s:
        return
    prompt_ts = s.get("user_prompt_ts") or 0
    if prompt_ts <= 0:
        return
    if now - prompt_ts < float(cfg["min_task_sec"]):
        return

    notify()
    s["user_prompt_ts"] = 0
    save_state(sessions)


# ---------------- Claude Code hook config ----------------

def hook_command(flag):
    if FROZEN:
        return f'"{SCRIPT_PATH.replace(chr(92), "/")}" {flag}'
    py = os.path.join(os.path.dirname(sys.executable), "python.exe").replace("\\", "/")
    script = SCRIPT_PATH.replace("\\", "/")
    return f'{py} "{script}" {flag}'


def apply_hooks(settings_path):
    data = {}
    if os.path.exists(settings_path):
        with open(settings_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    hooks = data.setdefault("hooks", {})
    hooks["UserPromptSubmit"] = [{"hooks": [{"type": "command",
                                             "command": hook_command("--mark"),
                                             "timeout": 10}]}]
    hooks["Stop"] = [{"hooks": [{"type": "command",
                                 "command": hook_command("--notify"),
                                 "timeout": 30}]}]
    os.makedirs(os.path.dirname(os.path.abspath(settings_path)), exist_ok=True)
    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ---------------- Config GUI (plain Tk, default look) ----------------

def run_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox
    import winsound

    cfg = load_config()
    T = texts(cfg)

    root = tk.Tk()
    root.title(T["win_title"])
    root.resizable(False, False)

    def pick(var, filetypes, initialdir=None):
        p = filedialog.askopenfilename(title=T["select_file"], filetypes=filetypes,
                                       initialdir=initialdir or os.path.dirname(var.get()) or None)
        if p:
            var.set(os.path.normpath(p))

    # ----- Hooks -----
    f1 = tk.LabelFrame(root, text=T["hooks_frame"], padx=10, pady=8)
    f1.pack(fill="x", padx=10, pady=(10, 5))
    f1.columnconfigure(1, weight=1)

    LBL = {"width": 10, "anchor": "w"}
    tk.Label(f1, text=T["settings_file"], **LBL).grid(row=0, column=0, sticky="w", padx=(0, 8), pady=3)
    settings_var = tk.StringVar(value=cfg["settings_path"])
    tk.Entry(f1, textvariable=settings_var, width=46).grid(row=0, column=1, sticky="ew", pady=3)
    tk.Button(f1, text=T["browse"], command=lambda: pick(
        settings_var, [(T["file_json"], "*.json"), (T["file_all"], "*.*")])).grid(
        row=0, column=2, padx=(8, 0), pady=3)

    def on_apply_hooks():
        sp = settings_var.get().strip()
        if not sp:
            return
        try:
            apply_hooks(sp)
            cfg["settings_path"] = sp
            save_config(cfg)
        except Exception as e:
            messagebox.showerror(T["write_failed"], str(e))
            return
        messagebox.showinfo(T["done_title"], T["done_msg"])

    tk.Button(f1, text=T["write_hooks"], command=on_apply_hooks).grid(
        row=1, column=2, sticky="e", pady=(6, 0))

    # ----- Notification -----
    f2 = tk.LabelFrame(root, text=T["notif_frame"], padx=10, pady=8)
    f2.pack(fill="x", padx=10, pady=5)
    f2.columnconfigure(1, weight=1)

    enabled_var = tk.BooleanVar(value=bool(cfg["sound_enabled"]))
    tk.Checkbutton(f2, text=T["enable_sound"], variable=enabled_var).grid(
        row=0, column=0, columnspan=3, sticky="w", pady=(0, 4))

    tk.Label(f2, text=T["toast_title"], **LBL).grid(row=1, column=0, sticky="w", padx=(0, 8), pady=3)
    title_var = tk.StringVar(value=cfg["toast_title"])
    tk.Entry(f2, textvariable=title_var, width=46).grid(
        row=1, column=1, columnspan=2, sticky="ew", pady=3)

    tk.Label(f2, text=T["toast_text"], **LBL).grid(row=2, column=0, sticky="w", padx=(0, 8), pady=3)
    body_var = tk.StringVar(value=cfg["toast_body"])
    tk.Entry(f2, textvariable=body_var, width=46).grid(
        row=2, column=1, columnspan=2, sticky="ew", pady=3)

    tk.Label(f2, text=T["sound_file"], **LBL).grid(row=3, column=0, sticky="w", padx=(0, 8), pady=3)
    sound_var = tk.StringVar(value=cfg["sound_file"])
    tk.Entry(f2, textvariable=sound_var, width=46).grid(row=3, column=1, sticky="ew", pady=3)
    tk.Button(f2, text=T["browse"], command=lambda: pick(
        sound_var, [(T["file_wav"], "*.wav"), (T["file_all"], "*.*")], MEDIA_DIR)).grid(
        row=3, column=2, padx=(8, 0), pady=3)

    tk.Label(f2, text=T["min_task_sec"], **LBL).grid(row=4, column=0, sticky="w", padx=(0, 8), pady=3)
    min_var = tk.StringVar(value=str(cfg["min_task_sec"]))
    tk.Spinbox(f2, from_=0, to=3600, increment=10, width=8, textvariable=min_var).grid(
        row=4, column=1, sticky="w", pady=3)

    ring_status = tk.Label(f2, anchor="w")

    def resolve_sound():
        p = sound_var.get().strip().strip('"')
        return p if os.path.isabs(p) else os.path.join(MEDIA_DIR, p)

    def on_preview():
        p = resolve_sound()
        if os.path.exists(p):
            winsound.PlaySound(p, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            ring_status.config(text=T["sound_not_found"])

    def on_save():
        p = resolve_sound()
        if not os.path.exists(p):
            ring_status.config(text=T["save_failed_not_found"])
            return
        try:
            min_sec = int(min_var.get().strip())
            if min_sec < 0:
                raise ValueError
        except ValueError:
            ring_status.config(text=T["min_task_invalid"])
            return
        cfg["toast_title"] = title_var.get().strip() or APP_NAME
        cfg["toast_body"] = body_var.get().strip() or T["default_toast_body"]
        cfg["sound_enabled"] = bool(enabled_var.get())
        cfg["sound_file"] = sound_var.get().strip().strip('"')
        cfg["min_task_sec"] = min_sec
        try:
            save_config(cfg)
            ring_status.config(text=T["saved"])
        except Exception as e:
            ring_status.config(text=T["save_failed_fmt"].format(err=e))

    btns = tk.Frame(f2)
    btns.grid(row=5, column=0, columnspan=3, sticky="ew", pady=(10, 0))
    tk.Button(btns, text=T["preview"], command=on_preview).pack(side="left")
    ring_status.pack(in_=btns, side="left", padx=(12, 0))
    tk.Button(btns, text=T["save"], command=on_save).pack(side="right")

    root.mainloop()


def main():
    ap = argparse.ArgumentParser(description="Claude Code task-completed notification")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--mark", action="store_true", help="UserPromptSubmit hook")
    g.add_argument("--notify", action="store_true", help="Stop hook")
    g.add_argument("--test", action="store_true", help="Send a test notification")
    g.add_argument("--ring", action="store_true", help="Play ring sound only (internal)")
    g.add_argument("--config", action="store_true", help="Open config GUI")
    args = ap.parse_args()

    try:
        if args.config:
            run_gui()
        elif args.ring:
            play_ring()
        elif args.mark:
            cmd_mark()
        elif args.notify:
            cmd_notify()
        elif args.test:
            notify()
    except Exception:
        pass  # Hooks stay silent on any error so Claude Code is never blocked.


if __name__ == "__main__":
    main()
