"""Query Codex app-server over local stdio. No model request or account required."""
import json
import os
from pathlib import Path
import subprocess
import threading


def executable():
    # Avoid shell shims, the current directory and relative search entries.
    roots = [Path(p.strip('"')) for p in os.get_exec_path()]
    roots += [Path(os.environ["APPDATA"])/"npm", Path.home()/".local/bin"]
    for root in roots:
        if not root.is_absolute() or root.drive.startswith("\\") or root.resolve() == Path.cwd().resolve():
            continue
        direct = root/"codex.exe"
        if direct.is_file():
            return direct
        npm = root/"node_modules/@openai/codex"
        for vendor in (npm/"vendor", npm/"node_modules/@openai/codex-win32-x64/vendor",
                       npm/"node_modules/@openai/codex-win32-arm64/vendor"):
            for folder in ("x86_64-pc-windows-msvc", "aarch64-pc-windows-msvc"):
                for sub in ("bin", "codex"):
                    path = vendor/folder/sub/"codex.exe"
                    if path.is_file():
                        return path
    return None


def evaluate(rows, dest):
    expected = (dest/"SKILL.md").resolve()
    matches = [item for row in rows for item in row["skills"]
               if item.get("name") == "glm-worker"]
    if not matches:
        return False, "未找到 glm-worker，请检查 CODEX_HOME 和技能列表。"
    for item in matches:
        if Path(item["path"]).resolve() == expected:
            if item.get("enabled") is True:
                return True, "已识别且启用，路径一致。"
            return False, "已发现但未确认启用，请在 Codex 技能设置中检查。"
    return False, "只检测到其他路径的同名技能，请检查重复安装。"


def query(exe, dest):
    home = Path(os.environ.get('CODEX_HOME') or Path.home()/'.codex').resolve()
    proc = subprocess.Popen([str(exe), "app-server"], cwd=home,
                            env=dict(os.environ, CODEX_HOME=str(home)),
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL)
    timer = threading.Timer(20, proc.kill)
    timer.start()

    def send(message):
        proc.stdin.write((json.dumps(message) + "\n").encode())
        proc.stdin.flush()

    try:
        send({"id": 1, "method": "initialize", "params": {
            "clientInfo": {"name": "glm-worker-setup", "version": "2.2.0"}}})
        for raw in proc.stdout:
            msg = json.loads(raw)
            if msg.get("id") == 1 and "result" in msg:
                send({"method": "initialized"})
                send({"id": 2, "method": "skills/list",
                      "params": {"cwds": [str(home)], "forceReload": True}})
            elif msg.get("id") == 2:
                return evaluate(msg["result"]["data"], dest)
            elif "error" in msg:
                break
        return None, "查询超时或接口不可用，请更新 Codex CLI，再运行 doctor.cmd。"
    finally:
        timer.cancel()
        proc.stdin.close()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
        proc.stdout.close()


def discover(dest):
    try:
        exe = executable()
        if not exe:
            return None, ("未找到 Codex CLI。可先在新对话中检查 $glm-worker，"
                          "或安装 https://developers.openai.com/codex/cli/ 后重开终端运行 doctor.cmd。")
        return query(exe, dest)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        return None, "无法读取技能列表，请检查 codex --version 后运行 doctor.cmd。"
