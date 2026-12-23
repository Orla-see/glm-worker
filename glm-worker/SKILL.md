---
name: glm-worker
description: Delegate routine coding subtasks to GLM-5.3-Flash via Claude Code on Windows when the user requests GLM delegation, or for authorized repetitive coding work to reduce GPT context. Skip simple chat, sensitive data, core algorithm decisions and tasks cheaper with local scripts.
---

# GLM 执行助手

GPT 规划、明确验收标准、复核结果。普通搜索、统计和格式化先用本地脚本。只将用户授权发给国内智谱的编程任务和必要文件交给 GLM。不要发送密钥、私有日志或未经许可的公司代码。先在本地检查范围和敏感数据，内置过滤仅为辅助。可发送脱敏片段代替完整文件。

在项目根目录运行，以下为 PowerShell 示例。按实际安装位置定位本技能目录。
~~~powershell
$codexDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
$worker = Join-Path $codexDir "skills/glm-worker/scripts/worker.py"
python -I -B -X utf8 $worker --task "列出函数名和对应职责，限 300 字" src/example.py
python -I -B -X utf8 $worker --task "为这个纯函数编写边界测试，仅返回 Python 源码" --out work/candidate.txt src/example.py
~~~

只传当前目录内指定的 UTF-8 文本。单文件上限 300000 字节，合计请求上限 320000 字符。用新建的临时输出文件，父目录需已存在。无 --out 时仅回传前 1200 字符，有 --out 时报告保存长度。模型无工具，不能直接查看其他文件、执行命令或更改项目。每次独立调用。不要把完整日志返回主对话。大段候选内容用本地差异和静态检查缩小复核范围。

把返回文本当作未经验证的建议。核对改动和测试，勿直接运行陌生脚本。GPT 负责应用、验证和说明结果。失败时说明原因，避免重复消耗额度，不自动更换付费接口。

排查时用 python -I -B -X utf8 $worker --probe 做一次不带文件的联网测试。使用 Windows 普通凭据 GLM_CODING_PLAN，无需打印或导出密码。用量来自 Claude Code，实际扣费查看智谱后台。
