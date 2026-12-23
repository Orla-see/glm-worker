# GLM Worker 的 Codex 安装入口

仅在用户要求安装或更新此工具时执行。浏览、审查、开发和测试仓库时不要安装。此文件只用于仓库，勿复制为用户的全局配置。

1. 使用用户自己的 Windows 桌面和普通用户身份。在可写的临时目录获取完整仓库，避免改动用户当前项目。已有完整副本时可直接使用。不要先用通用技能安装器单独复制 `glm-worker/`，这样会缺少安装记录和本机路径。
2. 检查 Python 3.10+、Tkinter 和 Claude Code。检查可选的 Codex CLI（`codex --version`），缺少它时仍能安装，但请说明无法自动验证技能识别。审阅 `discovery.py`、`setup.py`、`glm-worker/scripts/host.py` 与 `worker.py`。缺依赖时说明缺少哪项，参照 README 提供官方安装方式。不要绕过系统授权或覆盖用户原有技能。
3. 在仓库根目录直接运行下列命令。第一条检查 Python 和 Tkinter。第二条打开本机向导，不需要终端输入。若只有 Python 启动器，两条命令的 `python` 均可换为 `py -3`。

```powershell
python -I -B -X utf8 -c "import sys, tkinter; print(sys.version); sys.exit(sys.version_info < (3, 10))"
python -I -B -X utf8 setup.py codex
```

4. 允许用户在桌面自行完成弹窗，等待进程退出。不要代填凭据、截图录入过程或要求将密钥发到聊天。若没有交互式桌面，提示在本机解压发行包并双击 install.cmd。
5. 根据程序输出分别汇报文件校验、Codex 识别、模型连接和全局规则。识别未验证时不要宣称已启用，指导用户在新的本机会话里检查。只有看到 `Probe OK` 才报告联网测试通过。若自检失败但安装完成，保留已装文件，按 README 排查。最后提示新开 Codex 对话并用 `$glm-worker` 试用。
