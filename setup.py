"""Interactive, per-user Windows installer. No package downloads."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "glm-worker"
sys.path.insert(0, str(SOURCE / "scripts"))
import host
sys.path.insert(0, str(ROOT))
import discovery

FILES = ("SKILL.md", "agents/openai.yaml", "scripts/worker.py", "scripts/host.py")
MARK = b"<!-- glm-worker:begin -->"
BLOCK = """
<!-- glm-worker:begin -->
## GLM Worker
GPT 负责规划、关键决策、审查和验收。无需逐次提醒，默认用 $glm-worker 处理可外发的重复编程子任务，优先用本地脚本处理确定性工作。仅发送获准交给国内智谱的最少脱敏内容。禁止外发凭据、私人数据或未经许可的代码。要求简短报告，复核候选改动，失败时本地继续。用户当次要求优先。
<!-- glm-worker:end -->
""".encode()


def yes(prompt, default=False):
    answer = input(prompt + (" [Y/n] " if default else " [y/N] ")).strip().lower()
    return answer in ("y", "yes") or (not answer and default)


def desktop_question(prompt, default=False):
    """Codex can launch a process without a usable terminal."""
    try:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
    except (ImportError, RuntimeError, OSError) as exc:
        raise SystemExit("请安装含 Tk 的 Python，并从本机 Windows 桌面运行。") from exc
    except Exception as exc:
        raise SystemExit("无法启动本机窗口，请在 Windows 桌面运行 install.cmd。") from exc
    try:
        root.withdraw()
        root.attributes("-topmost", True)
        return messagebox.askyesno("GLM Worker · Codex 安装向导", prompt, parent=root,
                                   default="yes" if default else "no")
    finally:
        root.destroy()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def replace(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".glm-tmp")
    with tmp.open("xb") as fp:
        fp.write(data)
    tmp.replace(path)


def check(dest):
    state = dest / ".glm-install.json"
    if not dest.exists():
        return None
    if not state.is_file():
        sys.exit("同名目录不属于此安装器，已保留。")
    record = json.loads(state.read_text(encoding="utf-8"))
    names = set(FILES) | {"cli.txt"}
    if set(record["files"]) != names:
        sys.exit("安装记录不匹配。")
    for name in names:
        p = dest / name
        if (p.resolve() != p.absolute() or not p.is_file()
                or digest(p.read_bytes()) != record["files"][name]):
            sys.exit("检测到自定义或缺失文件，停止以免覆盖。请先备份并还原：" + name)
    return record


def update(dest, rules, cli, auto):
    old = check(dest)
    data = rules.read_bytes() if rules.is_file() else b""
    data.decode("utf-8-sig")
    if b"\0" in data:
        sys.exit("AGENTS.md 需为 UTF-8。")
    if MARK in data and (not old or BLOCK not in data):
        sys.exit("已有同名或已修改规则，请先检查 AGENTS.md。")
    payload = {name: (SOURCE / name).read_bytes() for name in FILES}
    payload["cli.txt"] = str(cli).encode()
    record = {"files": {k: digest(v) for k, v in payload.items()},
              "created_rules": old["created_rules"] if old else not rules.exists()}
    for name, body in payload.items():
        replace(dest / name, body)
    replace(dest / ".glm-install.json", json.dumps(record).encode())
    new = data.replace(BLOCK, b"")
    if auto:
        new += BLOCK
    if new != data:
        replace(rules, new)


def uninstall(dest, rules):
    record = check(dest)
    if not record:
        sys.exit("未找到本安装器安装的技能。")
    if rules.exists():
        data = rules.read_bytes()
        if BLOCK in data:
            new = data.replace(BLOCK, b"", 1)
            if not new and record["created_rules"]:
                rules.unlink()
            else:
                replace(rules, new)
        elif MARK in data:
            print("自动分工段已被修改，保留供手动检查。")
    for name in (*FILES, "cli.txt", ".glm-install.json"):
        (dest / name).unlink()
    for p in (dest / "scripts", dest / "agents", dest):
        if not any(p.iterdir()):
            p.rmdir()
    print("已卸载。其他文件及 Windows 普通凭据保留。")


def probe(dest):
    subprocess.run([sys.executable, "-I", "-B", str(dest/"scripts/worker.py"), "--probe"],
                   check=True)


def verify(dest, ask, default):
    if not check(dest):
        sys.exit("技能文件不存在，请重新运行 install.cmd。")
    print("[1/3] 技能文件：校验通过", dest, flush=True)
    status, detail = discovery.discover(dest)
    label = {True: "通过", False: "未通过", None: "未验证"}[status]
    print("[2/3] Codex 识别：" + label + "。" + detail, flush=True)
    failed = status is False
    if ask("是否向智谱发送无文件算术测试？会消耗少量额度。", default):
        try:
            probe(dest)
        except (OSError, subprocess.SubprocessError):
            print("[3/3] 模型连接：失败。检查套餐密钥、网络和 Claude Code 版本。")
            failed = True
        else:
            print("[3/3] 模型连接：通过。")
    else:
        print("[3/3] 模型连接：已跳过，未验证。")
    if failed:
        sys.exit("文件已保留，请排查未通过的项目后运行 doctor.cmd。")
    print("请新开 Codex 会话，输入 $glm-worker 试用。")


def migrate(legacy, dest):
    check(legacy)
    allowed = set(FILES) | {"cli.txt", ".glm-install.json", "agents", "scripts"}
    if any(p.relative_to(legacy).as_posix() not in allowed or p.resolve() != p.absolute()
           for p in legacy.rglob("*")):
        sys.exit("旧目录包含额外文件或链接，已保留原目录。请先检查并备份。")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if legacy.drive.lower() != dest.drive.lower():
        sys.exit("无法跨盘迁移，旧版已保留。请备份后用旧版卸载程序移除旧技能再安装。")
    legacy.rename(dest)


def main():
    if sys.platform != "win32" or sys.version_info < (3, 10):
        sys.exit("需要 Windows 和 Python 3.10+（含 Tcl/Tk）：https://www.python.org/downloads/windows/")
    legacy = Path.home()/".agents/skills/glm-worker"
    home = Path(os.environ.get("CODEX_HOME") or Path.home()/".codex").resolve()
    dest = home/"skills/glm-worker"
    rules = home/"AGENTS.md"
    upgrading = legacy.exists() and legacy.resolve() != dest.resolve()
    if upgrading and dest.exists():
        sys.exit("发现两处同名技能，未改动任何文件。请检查 .agents/skills 和 CODEX_HOME/skills。")
    current = legacy if upgrading else dest
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode == "uninstall":
        if yes("删除本工具安装的文件和原样分工段？"):
            uninstall(current, rules)
        return
    if mode == "doctor":
        if not check(current):
            sys.exit("技能未安装。")
        cli = Path((current/"cli.txt").read_text(encoding="utf-8"))
        print("Claude Code 路径", cli)
        if not cli.is_file():
            print("Claude Code 路径已失效，请重新运行 install.cmd。")
        else:
            host.check_cli(cli)
        print("普通凭据", "已配置" if host.read_key() else "未配置")
        print("全局分工段", "已配置" if rules.exists() and BLOCK in rules.read_bytes() else "未配置")
        verify(current, yes, False)
        return
    if mode not in ("install", "codex"):
        sys.exit("install | codex | doctor | uninstall")
    old = check(current)
    try:
        import tkinter
    except ImportError:
        sys.exit("缺少 Tkinter。请修改 Python 安装，勾选 Tcl/Tk 和 IDLE，再重新运行。")
    cli = host.find_cli()
    print("安装位置", dest, "\n检测到 Claude Code", cli)
    ask = desktop_question if mode == "codex" else yes
    heading = "更新已有技能" if old else "安装技能"
    if upgrading:
        heading = f"迁移并更新旧版 {legacy} "
    if not ask(f"{heading}到 {dest}\n\nClaude Code 程序\n{cli}\n\n确认程序可信，并允许它使用你的智谱套餐凭据？"):
        sys.exit("已取消。")
    host.check_cli(cli)
    host.enroll()
    if (home/"AGENTS.override.md").is_file():
        print("存在 AGENTS.override.md，可能优先加载该文件，请手动核对。")
    auto = ask("允许在全局 AGENTS.md 启用自动分工，将获准的编程片段发给国内智谱？\n选择否只保留手动调用，并移除此安装器的自动分工段。",
               bool(old and rules.exists() and BLOCK in rules.read_bytes()))
    if upgrading:
        migrate(legacy, dest)
    try:
        update(dest, rules, cli, auto)
    except (Exception, SystemExit):
        if upgrading and not legacy.exists():
            dest.rename(legacy)
        raise
    print("自动分工规则段已写入" if auto else "未启用本安装器的自动分工规则")
    verify(dest, ask, True)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("操作已取消。")
    except subprocess.TimeoutExpired:
        sys.exit("Claude Code 版本检查超时。请运行 claude --version 检查本机安装。")
    except subprocess.CalledProcessError:
        sys.exit("自检未通过。请检查套餐、网络和 Claude Code 版本。")
    except Exception as exc:
        sys.exit("操作失败，请检查文件权限、安装记录和依赖：" + type(exc).__name__)
