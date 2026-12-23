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


def main():
    if sys.platform != "win32" or sys.version_info < (3, 10):
        sys.exit("需要 Windows 和 Python 3.10 或更新版本。")
    dest = Path.home()/".agents/skills/glm-worker"
    home = Path(os.environ.get("CODEX_HOME") or Path.home()/".codex").resolve()
    rules = home/"AGENTS.md"
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode == "uninstall":
        if yes("删除本工具安装的文件和原样分工段？"):
            uninstall(dest, rules)
        return
    if mode == "doctor":
        if not check(dest):
            sys.exit("技能未安装。")
        cli = Path((dest/"cli.txt").read_text(encoding="utf-8"))
        print("Claude Code 路径", cli)
        host.check_cli(cli)
        print("普通凭据", "已配置" if host.read_key() else "未配置")
        print("全局分工段", "已配置" if rules.exists() and BLOCK in rules.read_bytes() else "未配置")
        if yes("向智谱发送无文件算术测试，消耗少量额度？"):
            probe(dest)
        return
    if mode not in ("install", "codex"):
        sys.exit("install | codex | doctor | uninstall")
    legacy = home/"skills/glm-worker"
    if legacy.exists() and legacy.resolve() != dest.resolve():
        sys.exit("发现另一份同名技能，请先备份并将旧版移出技能目录：" + str(legacy))
    old = check(dest)
    cli = host.find_cli()
    print("安装位置", dest, "\n检测到 Claude Code", cli)
    ask = desktop_question if mode == "codex" else yes
    heading = "更新已有技能" if old else "安装技能"
    if not ask(f"{heading}到 {dest}\n\nClaude Code 程序\n{cli}\n\n确认程序可信，并允许它使用你的智谱套餐凭据？"):
        sys.exit("已取消。")
    host.check_cli(cli)
    host.enroll()
    if (home/"AGENTS.override.md").is_file():
        print("存在 AGENTS.override.md，可能优先加载该文件，请手动核对。")
    auto = ask("允许在全局 AGENTS.md 启用自动分工，将获准的编程片段发给国内智谱？\n选择否只保留手动调用，并移除此安装器的自动分工段。",
               bool(old and rules.exists() and BLOCK in rules.read_bytes()))
    update(dest, rules, cli, auto)
    check(dest)
    print("自动分工规则段已写入" if auto else "未启用本安装器的自动分工规则")
    print("安装完成。请新开 Codex 会话，输入 $glm-worker 使用。")
    if ask("安装已完成。向智谱发送无文件算术测试，消耗少量额度？", True):
        probe(dest)
    else:
        print("跳过联网测试，尚未验证模型连接。")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("操作已取消。")
    except subprocess.CalledProcessError:
        sys.exit("自检未通过。请检查套餐、网络和 Claude Code 版本。")
    except Exception as exc:
        sys.exit("操作失败，请检查文件权限、安装记录和依赖：" + type(exc).__name__)
