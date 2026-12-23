"""Windows only. Never take a token on the command line."""
import ctypes as c
import os
import re
import subprocess
from pathlib import Path

TARGET = "GLM_CODING_PLAN"
MODEL = "glm-5.3-flash"


class Cred(c.Structure):
    _fields_ = [
        ("flags", c.c_uint32), ("kind", c.c_uint32), ("name", c.c_wchar_p),
        ("comment", c.c_wchar_p), ("time", c.c_uint32 * 2), ("size", c.c_uint32),
        ("blob", c.c_void_p), ("persist", c.c_uint32), ("count", c.c_uint32),
        ("attrs", c.c_void_p), ("alias", c.c_wchar_p), ("username", c.c_wchar_p)
    ]


def read_key():
    p = c.POINTER(Cred)()
    api = c.windll.advapi32
    if not api.CredReadW(TARGET, 1, 0, c.byref(p)):
        if c.GetLastError() == 1168:
            return None
        raise SystemExit("无法读取当前用户的 Windows 普通凭据。")
    try:
        k = c.string_at(p.contents.blob, p.contents.size).decode("utf-16-le")
        if not valid(k):
            raise SystemExit("凭据格式有误，请在 Windows 凭据管理器更新普通凭据。")
        return k
    finally:
        api.CredFree(p)


def valid(value):
    return bool(re.fullmatch(r"[\x21-\x7e]{8,1280}", value))


def enroll():
    if read_key():
        return
    import tkinter as tk
    from tkinter import simpledialog
    root = tk.Tk()
    root.withdraw()
    try:
        k = simpledialog.askstring("GLM Worker · 本机保存",
            "输入国内智谱 Coding Plan API Key\n保存到 Windows 普通凭据 GLM_CODING_PLAN\n取消将停止安装。",
            show="*", parent=root)
    finally:
        root.destroy()
    if not k or not valid(k):
        raise SystemExit("已取消或格式无效，未写入密钥。")
    raw = k.encode("utf-16-le")
    buf = c.create_string_buffer(raw)
    record = Cred(kind=1, name=TARGET, size=len(raw), blob=c.addressof(buf),
                  persist=2, username="glm")
    try:
        if not c.windll.advapi32.CredWriteW(c.byref(record), 0):
            raise SystemExit("写入 Windows 凭据失败。")
    finally:
        c.memset(buf, 0, len(buf))


def find_cli():
    # Never search the project directory or execute a .cmd/.ps1 shim.
    local = Path(os.environ["LOCALAPPDATA"])
    roots = [Path.home()/".local/bin", local/"nodejs", Path(os.environ["APPDATA"])/"npm",
             Path(os.environ["ProgramFiles"])/"nodejs"]
    for item in os.get_exec_path():
        folder = Path(item.strip('"'))
        if folder.is_absolute() and folder.drive and not folder.drive.startswith("\\"):
            roots.append(folder)
    for folder in roots:
        if folder.resolve() == Path.cwd().resolve():
            continue
        for suffix in ["claude.exe", "node_modules/@anthropic-ai/claude-code/bin/claude.exe"]:
            path = folder / suffix
            if path.is_file():
                return path.resolve()
    raise SystemExit("未找到 claude.exe。请从 https://code.claude.com/docs/en/setup 安装官方 Claude Code，重开终端运行 claude --version 后重试。")


def check_cli(path):
    r = subprocess.run([str(path), "--version"], capture_output=True, timeout=20,
                       cwd=os.environ["SystemRoot"])
    if r.returncode or b"Claude Code" not in r.stdout:
        raise SystemExit("无法识别 Claude Code，请更新官方版本。")
    print("Claude Code", r.stdout.decode(errors="replace").strip())
