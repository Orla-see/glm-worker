# GLM Worker · Windows 中文版

GLM Worker 是一个 Codex 技能。你在 Codex 里提出需求，Codex 负责拆分任务和检查结果，Claude Code 负责把指定的编程任务交给国内智谱 GLM-5.3-Flash。GLM 可以整理代码、起草测试、提出修改建议，不能直接执行命令或改写项目。

**两种安装方式任选一种，安装结果相同。** 想让 Codex 帮你启动向导，选方式 A。想自己下载安装包，选方式 B。

## 1. 安装前准备

两种方式都需要以下环境。使用自己的 Windows 普通账号即可，安装器不会自动安装缺少的软件。

| 准备项 | 如何确认 |
|---|---|
| Windows 10/11 和 Codex | 能在本机打开 Codex、登录并创建对话。自动检查技能列表需要 [Codex CLI](https://developers.openai.com/codex/cli/)（命令行工具），可用 `codex --version` 检查 |
| [Python 3.10 或更新版本](https://www.python.org/downloads/windows/) | 在终端运行 `python --version` 查看版本，再运行 `python -m tkinter`。弹出窗口说明图形组件可用 |
| [Claude Code](https://code.claude.com/docs/en/setup) | 运行 `claude --version` 能看到版本号。安装器需要找到 `claude.exe`，建议使用官方原生安装版 |
| [国内智谱 Coding Plan](https://bigmodel.cn/) | 在「个人编程套餐 → 套餐概览」创建套餐专用 API Key，确认套餐支持 GLM-5.3-Flash |

本工具无需 Claude 会员、额外的 Python 包或 OpenAI API Key。当前仅支持国内智谱接口。请按[智谱的 Claude Code 接入说明](https://docs.bigmodel.cn/cn/coding-plan/tool/claude)在套餐允许的编程场景下使用。

> **密钥只在可信的本机弹窗中输入。** 不要发到 Codex 对话、命令行或 GitHub。

## 2. 选择一种方式启动安装

| | 方式 A · 让 Codex 安装 | 方式 B · 手动下载安装包 |
|---|---|---|
| 从哪里开始 | Windows 本机的 Codex 对话 | [GitHub 最新发行版](https://github.com/Orla-see/glm-worker/releases/latest) |
| 如何启动 | 发送下方安装请求 | 解压后双击 `install.cmd` |
| 如何确认选项 | 在桌面弹窗中选择「是」或「否」 | 在命令窗口输入 `y` 或 `n` 并回车，密钥另用弹窗输入 |

### 方式 A · 让 Codex 安装

在本机 Codex 新建对话，发送以下内容。

```text
帮我安装 https://github.com/Orla-see/glm-worker
```

按需批准下载仓库和启动本机向导。看到 Claude Code 路径确认窗口后，直接进入第 3 步。

如果 Codex 只给出文字说明，可以补充「请按仓库的 AGENTS.md 获取完整项目，在 Windows 桌面启动 setup.py codex 向导」。如果当前环境无法弹窗，改用方式 B。

安装向导的执行步骤见 [Codex 安装指引](AGENTS.md)。

### 方式 B · 手动下载安装包

1. 打开 [GitHub 最新发行版](https://github.com/Orla-see/glm-worker/releases/latest)，展开 **Assets**。
2. 下载文件名以 `glm-worker-windows-` 开头的 ZIP 安装包。核对发布者和 `SHA256SUMS.txt` 中的校验值，然后完整解压。
3. 打开解压后的 `glm-worker` 文件夹，双击 **install.cmd**。看到 Claude Code 路径后，进入第 3 步。

保留解压目录，后续自检和卸载会用到里面的脚本。

## 3. 完成安装向导

无论选 A 还是 B，按以下顺序完成确认。

| 顺序 | 提示 | 如何选择 |
|---|---|---|
| 1 | 确认 Claude Code 路径 | 确认显示的是自己安装的 `claude.exe` 后选「是」。路径陌生时选「否」退出检查 |
| 2 | 输入智谱密钥 | 在本机弹窗中输入套餐 API Key。已有同名 Windows 普通凭据时会跳过，取消输入会停止安装 |
| 3 | 启用全局自动分工 | 首次默认「否」，需要时手动指定 `$glm-worker`。选「是」会让 Codex 在所有项目中默认将适合委派且允许外发的编程任务交给 GLM |
| 4 | 联网自检 | 建议选「是」。向智谱发送一道算术题，不带项目文件，消耗少量套餐额度 |

### 如何判断能否使用

安装向导与 **doctor.cmd** 分开报告三项结果。只有三项都通过时，才完成了文件、技能识别和模型连接验证。

| 检查项 | 通过的依据 | 未通过或未验证时 |
|---|---|---|
| 1/3 技能文件 | 已安装的文件与安装记录中的校验值一致 | 检查同名目录、文件改动和写入权限 |
| 2/3 Codex 识别 | 本机 Codex CLI 返回的技能列表中，`glm-worker` 已启用且路径与安装位置一致 | 检查 CLI 版本、技能启用状态和 `CODEX_HOME`。若未安装 CLI，仍可新开对话手动检查技能 |
| 3/3 模型连接 | 看到 `Probe OK`，表示 GLM 返回了预期答案 | 跳过测试会显示「未验证」。核对密钥、额度和网络后运行 **doctor.cmd** |

技能识别使用独立的本机 Codex 进程，最多等待约 20 秒。它不会向 GPT 发送提示词。已打开的桌面会话可能需要重启才会刷新。

## 4. 在 Codex 中试用

新开一个 Codex 对话，必要时重启 Codex。先用下面的示例试一次，无需发送项目代码。

```text
用 $glm-worker 为 Python 函数 def twice(n): return n * 2 起草三个边界测试。
允许把这个示例发给国内智谱。请检查断言后再回答。
```

启用自动分工后，适合委派的任务可以省略技能名。Codex 会根据任务和项目指令判断是否调用 GLM，简单计算优先用本地脚本处理。

用量报告显示 Claude Code 返回的输入、输出和缓存 Token。实际套餐消耗请看智谱后台，无法仅凭这份报告推算节省了多少 GPT Token。

## 自检、升级与卸载

通过方式 A 安装且手边没有脚本时，可从[最新发行版](https://github.com/Orla-see/glm-worker/releases/latest)下载并解压安装包，直接运行下表中的脚本，无需先重装。

| 操作 | 方法 |
|---|---|
| 检查依赖、凭据和分工段 | 双击 **doctor.cmd**，可选联网测试 |
| 更新或切换自动分工 | 解压新版本，重新运行 **install.cmd**。原安装器管理的文件若被手动修改会停止覆盖 |
| 卸载 | 双击 **uninstall.cmd**，输入 y。仅删除受管且未修改的文件及原样规则段，额外文件保留 |
| 清除凭据 | 卸载默认保留凭据。确认无其他程序依赖后，在 Windows 凭据管理器手动删除对应普通凭据 |

技能默认安装到 `%CODEX_HOME%\skills\glm-worker`，未设置 `CODEX_HOME` 时使用 `%USERPROFILE%\.codex\skills\glm-worker`。分工段写入 `%CODEX_HOME%\AGENTS.md`，未设置时为 `%USERPROFILE%\.codex\AGENTS.md`。保留原有 UTF-8 内容。存在 AGENTS.override.md 时，请确认实际加载的规则。原 Claude Code 配置不变。

## 密钥保存与代码外发范围

- 星号只遮挡显示。请仅在可信本机的安装弹窗输入。不要将密钥发到聊天、工单、命令参数、项目文件或截图。若使用复制粘贴，请注意剪贴板历史和同步。
- 密钥存入当前用户的 Windows **普通凭据**，名称为 `GLM_CODING_PLAN`。工具不把密钥写入安装文件、命令参数或全局环境变量。运行时 Python 会读取明文，通过子进程环境传给 Claude Code。相同登录身份下的程序可能读取凭据，具备相应权限的程序也可能查看进程内存或环境。只在可信设备使用。详见 [Microsoft 凭据读取说明](https://learn.microsoft.com/en-us/windows/win32/api/wincred/nf-wincred-credreadw)。
- 如需提前保存密钥，可在安装前进入控制面板 → 凭据管理器 → Windows 凭据 → **添加普通凭据**，地址填 `GLM_CODING_PLAN`，用户名填 `glm`，密码填套餐密钥。不要选择域密码。
- 更换密钥时在凭据管理器中编辑该记录，运行 **doctor.cmd** 测试。怀疑泄露时先在智谱后台撤销旧密钥。
- 指定文件的相对路径、文本和任务会经 Claude Code 发往 `https://open.bigmodel.cn/api/anthropic`。仅发送获准外发的最少内容。过滤器只能识别部分敏感信息。请在本地先脱敏。使用独立临时配置和工作目录，禁用内置工具和会话保存，不能替代系统级安全隔离。
- 限当前工作目录内明确指定的 UTF-8 文本。单文件最多 300000 字节，请求最多 320000 字符，默认只回传前 1200 个字符。详细参数见 [SKILL.md](glm-worker/SKILL.md)。候选结果必须审查后再应用。

## 常见问题

- **缺少 Codex CLI**　按[官方指引](https://developers.openai.com/codex/cli/)安装，重开终端运行 `codex --version`，再双击 **doctor.cmd**。
- **找不到 Python**　检查 PATH 和 Windows 应用执行别名。推荐安装包含 Tcl/Tk 的 Python 官方发行版，重开终端。
- **找不到 Claude Code**　检查原生程序或 npm 安装目录是否在 PATH。单独的脚本别名不够。程序移动后重新安装技能。
- **发现旧版**　重新运行安装向导，可在确认后迁移同一盘内由旧版安装器管理的 `.agents\skills\glm-worker`。两处同名、文件被修改或包含额外文件时会停止，不自动覆盖。请先备份并核对。原型版的自定义规则不会自动迁移。
- **401、403 或 429**　先核对套餐专用密钥和模型权限，再检查套餐额度和限流。网络或证书错误请联系网络管理员，不要关闭证书校验。
- **无联网权限**　Codex 运行环境可能需要单独批准联网。自检成功不代表所有工作区都已授权。
- **脚本被拦截**　核对来源和组织策略，不要关闭防护。若安装中途停止，请检查是否已创建普通凭据。

开发者可在解压目录运行 `python -I -B -X utf8 test_setup.py -v` 执行离线测试。该命令不使用真实凭据。
