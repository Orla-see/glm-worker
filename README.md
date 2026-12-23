# GLM Worker · Windows 中文版

让 Codex 负责规划和验收，让国内智谱 GLM-5.3-Flash 通过 Claude Code 处理指定的编程子任务。适合整理代码、起草测试和生成候选改动。GLM 不能直接执行命令或写入项目。

[下载 Windows 安装包](https://github.com/Orla-see/glm-worker/releases/latest) · [智谱接入说明](https://docs.bigmodel.cn/cn/coding-plan/tool/claude) · [Codex 技能说明](https://developers.openai.com/codex/skills/)

## 在 Codex 里一句话安装

在 **Windows 本机 Codex** 新建对话，复制这一行。

```text
帮我安装 https://github.com/Orla-see/glm-worker
```

**给执行安装的 Codex**　这是一个带配置向导的技能。获取完整仓库，阅读 [AGENTS.md](AGENTS.md) 中的安装步骤，检查环境和源码后在仓库根目录运行 `python -I -B -X utf8 setup.py codex`。仅复制技能子目录会缺少 Claude Code 路径和本机凭据配置。请勿在聊天中索取密钥。

你会看到本机弹窗，依次确认 Claude Code 路径、首次录入智谱套餐密钥、选择是否启用全局分工，以及是否联网自检。已保存普通凭据时跳过密钥输入。安装后新开对话。

这是一条给 Codex 的自然语言请求。是否能直接启动取决于本机执行和联网权限，系统可能要求批准。若只收到安装说明，可补充「请按仓库 README 的 Codex 安装步骤，在我的 Windows 桌面启动 setup.py codex 向导」。没有桌面或无法启动时，使用下方双击安装方式。

## 安装前

使用自己的 Windows 普通用户账号。无需管理员权限。准备以下环境。

| 需要 | 检查方式 |
|---|---|
| Windows 10/11 和支持用户技能的 Codex | 在 Codex 中可以选择技能 |
| [Python](https://www.python.org/downloads/windows/) 3.10+，含 Tkinter | 在终端运行 `python --version` 和 `python -m tkinter`，后者应弹出窗口 |
| [Claude Code](https://code.claude.com/docs/en/setup) | 运行 `claude --version`，需有可执行的 `claude.exe`。推荐当前官方原生版本 |
| 国内智谱 Coding Plan | 在[智谱平台](https://bigmodel.cn/)的个人编程套餐概览创建套餐专用 API Key，确认可用 GLM-5.3-Flash |

安装器不会自动下载软件。无需另装 Python 包、购买 Claude 会员或提供 OpenAI API Key 给本工具。使用 Codex 本身需要相应账号权限。当前仅支持国内接口，不支持海外 Z.ai 或自建代理。请遵守套餐条款，在支持的编程场景下使用。

## 双击安装

1. 从 Releases 下载 ZIP，解压到本地目录。核对发布者和校验值。请勿直接在压缩包里运行。
2. 双击 **install.cmd**。核对显示的 Claude Code 路径是否来自你的可信安装。无误后输入 `y` 回车。路径陌生则退出检查。
3. 首次安装在本地弹窗输入自己的套餐密钥，点击确定。已有同名普通凭据会直接复用，不会弹窗。取消输入会停止安装。
4. 选择是否启用全局自动分工。首次默认 **否**，直接回车仅安装技能。选择 **y** 会在全局 AGENTS.md 追加带标记的分工规则，适用于所有项目。只希望按需调用或常处理保密项目时，建议选择否。
5. 选择是否联网自检。默认发送一道算术题，不带文件，会消耗少量智谱额度。看到 `Probe OK` 表示收到预期答案。选择 n 可跳过。安装后新开 Codex 会话，必要时重启 Codex。

### 第一次使用

在 Codex 输入以下示例，先用虚构代码验证流程。

> 用 $glm-worker 给 Python 函数 def twice(n): return n * 2 起草三个边界测试。允许把这个示例发给国内智谱。请你检查断言后再回答。

启用自动分工后，对适合委派且允许外发的工作可省略技能名。它依赖 Codex 遵循指令，不强制拦截每条消息。简单计算优先交给本地脚本。用量报告显示 Claude Code 返回的输入、输出和缓存 Token，不代表套餐扣费或 GPT 节省量。实际额度请看智谱后台。

## 密钥与代码的边界

- 星号只遮挡显示。请仅在可信本机的安装弹窗输入。不要将密钥发到聊天、工单、命令参数、项目文件或截图。若使用复制粘贴，请注意剪贴板历史和同步。
- 密钥存入当前用户的 Windows **普通凭据**，名称为 `GLM_CODING_PLAN`。工具不把密钥写入安装文件、命令参数或全局环境变量。运行时 Python 会读取明文，通过子进程环境传给 Claude Code。相同登录身份下的程序可能读取凭据，具备相应权限的程序也可能查看进程内存或环境。只在可信设备使用。详见 [Microsoft 凭据读取说明](https://learn.microsoft.com/en-us/windows/win32/api/wincred/nf-wincred-credreadw)。
- 可以不在安装器输入。先到控制面板 → 凭据管理器 → Windows 凭据 → **添加普通凭据**，地址填 `GLM_CODING_PLAN`，用户名填 `glm`，密码填套餐密钥。不要选择域密码。
- 更换密钥时在凭据管理器中编辑该记录，运行 **doctor.cmd** 测试。怀疑泄露时先在智谱后台撤销旧密钥。
- 指定文件的相对路径、文本和任务会经 Claude Code 发往 `https://open.bigmodel.cn/api/anthropic`。仅发送获准外发的最少内容。过滤器只能识别部分敏感信息。请在本地先脱敏。使用独立临时配置和工作目录，禁用内置工具和会话保存，不能替代系统级安全隔离。
- 限当前工作目录内明确指定的 UTF-8 文本。单文件最多 300000 字节，请求最多 320000 字符，默认只回传前 1200 个字符。详细参数见 [SKILL.md](glm-worker/SKILL.md)。候选结果必须审查后再应用。

## 自检、升级与卸载

| 操作 | 方法 |
|---|---|
| 检查依赖、凭据和分工段 | 双击 **doctor.cmd**，可选联网测试 |
| 更新或切换自动分工 | 解压新版本，重新运行 **install.cmd**。原安装器管理的文件若被手动修改会停止覆盖 |
| 卸载 | 双击 **uninstall.cmd**，输入 y。仅删除受管且未修改的文件及原样规则段，额外文件保留 |
| 清除凭据 | 卸载默认保留凭据。确认无其他程序依赖后，在 Windows 凭据管理器手动删除对应普通凭据 |

技能默认安装到 `%USERPROFILE%\.agents\skills\glm-worker`。分工段写入 `%CODEX_HOME%\AGENTS.md`，未设置时为 `%USERPROFILE%\.codex\AGENTS.md`。保留原有 UTF-8 内容。存在 AGENTS.override.md 时，请确认实际加载的规则。原 Claude Code 配置不变。

### 常见问题

- **找不到 Python**　检查 PATH 和 Windows 应用执行别名。推荐安装包含 Tcl/Tk 的 Python 官方发行版，重开终端。
- **找不到 Claude Code**　检查原生程序或 npm 安装目录是否在 PATH。单独的脚本别名不够。程序移动后重新安装技能。
- **发现旧版**　先备份并将旧技能移出技能目录，检查旧分工段避免重复。原型版的自定义规则不会自动迁移。
- **401、403 或 429**　先核对套餐专用密钥和模型权限，再检查套餐额度和限流。网络或证书错误请联系网络管理员，不要关闭证书校验。
- **无联网权限**　Codex 运行环境可能需要单独批准联网。自检成功不代表所有工作区都已授权。
- **脚本被拦截**　核对来源和组织策略，不要关闭防护。若安装中途停止，请检查是否已创建普通凭据。

开发者可在解压目录运行 `python -I -B -X utf8 test_setup.py -v` 执行离线测试。该命令不使用真实凭据。
