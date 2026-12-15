<p align="center">
  <strong>简体中文</strong> · <a href="./README.en.md">English</a>
</p>

<h1 align="center">Agent Relay</h1>

<p align="center"><strong>让下一个 Agent 直接接着做，而不是从头再问一遍。</strong></p>

<p align="center">
  Agent Relay 只安装一次，就把项目目标、当前任务、动作记录、状态快报、版本封存和多 Agent 协作能力留在项目里。
</p>

<p align="center">
  <img src="./docs/demo.gif" alt="Agent Relay 从 Agent 自动安装 Skill 到生成项目状态快报的 30 秒演示" width="900">
</p>

<p align="center">
  <a href="https://github.com/chopperH0824/agent-relay/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/chopperH0824/agent-relay/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/chopperH0824/agent-relay/releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/chopperH0824/agent-relay"></a>
  <a href="./LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-16a34a.svg"></a>
  <a href="https://github.com/chopperH0824/agent-relay/stargazers"><img alt="GitHub Stars" src="https://img.shields.io/github/stars/chopperH0824/agent-relay?style=flat"></a>
  <a href="https://agentskills.io"><img alt="Agent Skills compatible" src="https://img.shields.io/badge/Agent%20Skills-compatible-2563eb"></a>
</p>

[最新版本](https://github.com/chopperH0824/agent-relay/releases/latest) · [自然语言用法](#直接对-agent-说) · [卸载还原](#卸载与还原) · [可视化架构](./docs/agent-relay-simple.html) · [完整协议](./skills/agent-relay/references/PROTOCOL.md) · [安全边界](./skills/agent-relay/references/SECURITY.md)

## Quick Start

把这句话发给 Agent：

```text
请帮我在当前项目安装并启用 Agent Relay：https://github.com/chopperH0824/agent-relay
```

或手动安装：

```bash
npx skills add chopperH0824/agent-relay --skill agent-relay
```

手动安装后对 Agent 说：

> **启用 Agent Relay**

Agent 会审查 Skill、识别当前 Harness、预览将要写入的文件；你确认一次后完成初始化和自检。以后正常提需求即可。想看状态，直接问：

> **项目现在做到哪了？**

## 直接对 Agent 说

用户不需要记住 Relay 命令。安装后继续用自然语言描述意图：

- 继续工作：**“先读取 Agent Relay 的交接状态，然后继续实现导出功能。”**
- 查看状态：**“汇报这个项目现在做到哪了、当前阻塞和下一步。”**
- 记录目标：**“把‘长期提供无障碍操作’记录为项目目标。”**
- 保存接手点：**“保存当前接手点，记录已改文件、验证结果和下一步。”**
- 并行协作：**“先检查写范围冲突，再让两个 Agent 分工。”**
- 封存交付：**“这是最终交付版，请先预览，再封存 `dist/final.pdf`。”**
- 检查健康：**“检查 Agent Relay 是否完整、是否有过期任务或敏感信息。”**
- 卸载还原：**“卸载 Agent Relay，并把项目恢复到未安装 Relay 的结构；先预览并说明会删除和保留什么。”**

Agent 将自然语言意图转换为项目内操作。历史目标只提供上下文，当前消息始终优先。

## 适用与不适用

| 适合 | 不适合 |
| --- | --- |
| 项目会在 Codex、Claude、Cursor、Pi、Qoder、TRAE 等 Agent 之间切换 | 只进行一次、无需后续接手的临时对话 |
| 需要快速回答“现在做到哪了” | 希望自动保存完整聊天或模型思维过程 |
| 需要区分工作稿和已交付版本 | 需要云端项目管理、团队账号或远程数据库 |
| 多个 Agent 可能并行修改不同文件 | 需要跨机器、NFS 或网盘目录的强一致分布式锁 |
| 希望项目自己长期保留交接能力 | 希望项目指令绕过系统、组织或用户权限策略 |

> [!NOTE]
> **[v0.3.1](./docs/releases/v0.3.1.md)** 更新共享 Skill 时，Agent 会在更新前后检查指定目录中的项目，列出旧版、较新版本、本地修改和无法验证的安装。

## 它解决什么问题

一个项目经常在不同时间交给不同模型、桌面应用或命令行 Agent。新的 Agent 通常不知道：

- 上一个 Agent 修改了什么、验证到哪里；
- 当前目标和下一步是什么；
- 哪个版本已经交付，哪些只是后续工作稿；
- 哪些文件正在被其他 Agent 修改；
- 历史流程依赖了什么 Harness、模型或本机能力；
- 当前环境是否能复用原来的做法。

Agent Relay 在项目里维护一个小而明确的交接层，让 Agent 先读取事实，再执行当前请求。

**历史目标只用于提醒。用户当前明确消息始终优先。**

## 五项核心能力

| 能力 | 自动行为 | 解决的问题 |
| --- | --- | --- |
| 按主题接手 | 读取交接，按产品、关键词和路径查阅历史决定与进度 | 新对话只看到上一件无关工作 |
| 自动记录 | 任务结束时记录结果、文件、验证和下一步 | 对话切换后丢失可执行上下文 |
| 快速汇报 | `relay report` 固定格式输出当前情况 | 为回答状态而翻阅全部历史 |
| 按需封版 | 明确要求保留版本时才创建独立的 `vNNN` 归档 | 日常交付产生过多副本 |
| 自动协调 | 任务租约和写入范围冲突检测，可选跨 worktree 共享租约 | 多 Agent 同时修改同一文件 |

## 为什么只安装一次

项目运行时由 Skill 安装，旧项目还能用共享 Skill 查阅原有历史。

```mermaid
flowchart LR
    A[安装 Agent Relay Skill] --> B[在目标项目运行一次 init]
    B --> C[写入项目指令和 Skill 入口]
    C --> D[复制项目内 relay.py]
    D --> E[创建 HANDOFF 与状态目录]
    E --> F[doctor 验证]
```

以后依靠项目入口继续运行，不依赖用户再次触发安装 Skill：

```mermaid
flowchart LR
    A[新 Agent 打开项目] --> B[加载 AGENTS / Skill / Harness 规则]
    B --> C[读取 HANDOFF 与 report]
    C --> D[认领任务和写范围]
    D --> E[执行当前请求]
    E --> F[finish 并刷新交接]
```

它不是后台守护进程，不持续占用 CPU，也不监听端口。Agent 只在进入项目、开始任务、检查点、完成任务和封版时运行短命令。

## 安装方式

### 方式 A（推荐）：由 Agent 安装

使用 [Quick Start](#quick-start) 中的那条消息。Agent 应先审查 [`SKILL.md`](./skills/agent-relay/SKILL.md) 和运行脚本，再根据当前 Harness 选择项目级安装入口。知道 Harness ID 时可以为 `npx skills` 补充 `--agent <id> --copy --yes`；无法可靠识别时应保留安装器选择步骤，不要猜测目标目录。

这条消息明确授权安装 Agent Relay，但 Harness 仍可能要求批准 Shell 命令。安装后的项目文件写入继续遵循 Relay 的 dry-run 和一次确认，不会因为自动安装而跳过。

### 方式 B：手动安装到当前项目

```bash
cd /path/to/project
npx skills add chopperH0824/agent-relay --skill agent-relay
```

安装器会让你选择检测到的 Agent。也可以明确指定：

```bash
DO_NOT_TRACK=1 npx skills add chopperH0824/agent-relay \
  --skill agent-relay \
  --agent codex \
  --copy \
  --yes
```

### 方式 C：全局安装安装器

适合在多个项目中分别初始化：

```bash
DO_NOT_TRACK=1 npx skills add chopperH0824/agent-relay \
  --skill agent-relay \
  --global
```

全局安装只让 Agent 找到“一次性安装器”。每个目标项目仍需单独确认一次初始化范围。

### 方式 D：GitHub CLI

```bash
gh skill preview chopperH0824/agent-relay agent-relay
gh skill install chopperH0824/agent-relay agent-relay --scope user
```

可用发布标签固定供应链版本：

```bash
gh skill install chopperH0824/agent-relay agent-relay@v0.3.1 --scope user
```

`npx skills` 是第三方安装工具并包含匿名遥测；可用 `DO_NOT_TRACK=1` 关闭。`gh skill` 需要 GitHub CLI 2.90.0+，当前仍是 preview 功能。安装前请审查 [`SKILL.md`](./skills/agent-relay/SKILL.md) 和运行脚本。

## 初始化会发生什么

安装完成后，用户只需说：

> **启用 Agent Relay**

Agent 会按固定安全顺序执行：

1. 确认当前项目根目录和 Harness。
2. 运行只读预览，列出所有创建、修改和跳过的路径。
3. 说明受管块、备份和适配器范围，只请求一次确认。
4. 按同一方案初始化，默认自动匹配当前项目已有的 Harness 入口。
5. 运行完整性检查并汇报当前状态。

需要控制适配范围时，也直接告诉 Agent：

- **“只安装最小通用入口。”** 对应 `minimal`。
- **“自动匹配这个项目已有的 Agent。”** 对应默认 `auto`。
- **“为所有已支持 Harness 安装入口。”** 对应 `all`。

同一配置重复初始化且文件无变化时，不重写交接、不追加事件、不创建备份。升级时保留已有说明和本地编辑过的独立入口。

### 更新已有项目

更新全局 Skill 不会自动改动已有项目的运行时。对 Agent 说：

> **把这个项目的 Agent Relay 更新到新版，保留现有适配范围和历史记录，先预览差异。**

使用新版安装器预览并确认后刷新。运行时需匹配已记录校验值或已知旧版源码。升级预览包含实际改写的文件与恢复方式，原有任务、事件和定版保留。只更新指定的项目。

## 在新对话里找回上次的决定

> **继续做面板交互。上次为什么保留实体按键？列出已经确认的决定和仍待验证的地方。**

支持本项目指令的 Agent 会从当前请求提取关键词，读取交接并按主题搜索。搜索覆盖目标、任务、全部中途进度和单独记录的决定。每条结果带日期、状态和来源，同一任务合并展示。原件仍需核实。已完成一项任务不能证明方案获得批准。

```bash
python3 .agent-relay/relay.py recall "面板|Panel" "交互" --limit 5
python3 .agent-relay/relay.py recall --scope docs --since 2026-01-01 --json
python3 .agent-relay/relay.py decision add "保留实体按键" --reason "评审确认戴手套时也要可用" --basis confirmed --topic "面板" --topic "交互"
python3 .agent-relay/relay.py decision list --history
```

新建议默认标为 `proposed`，用户已确认的决定才标为 `confirmed`。用 `--evidence` 关联现有项目文件，用 `--supersedes` 指向被替代的决定编号。个人偏好沿用用户级指令，日常查询只读当前项目。跨项目汇总时按授权清单逐个查询，无需数据库、网络服务或常驻程序。

**旧项目也能先查。** 在新版共享 Skill 目录运行下面的命令，可以读取 0.1.x 和 0.2.x 的历史。只读查询无需迁移。更新项目运行时后才能使用新写入命令和会话校验。

```bash
python3 scripts/relay.py recall --project-root "/path/to/project" "面板" "交互"
```

## 初始化后怎么用

继续像平常一样描述任务，不需要主动调用 Relay 生命周期命令。例如：

> **先读取项目交接状态，然后实现导出接口，并避免修改其他 Agent 正在处理的文件。**

项目入口会引导 Agent 在后台完成任务认领、环境记录和写范围声明。长任务需要暂停或换 Agent 时，可以说：

> **保存当前接手点：说明完成了什么、改了哪些文件、验证结果和下一步。**

任务结束时，Agent 会记录结果、验证和下一步，释放写入范围并刷新 `HANDOFF.md`。记录只包含可交接事实，不保存完整聊天或隐藏思维过程。

## 快速状态汇报

直接问 Agent：

> **项目现在做到哪了？**

需要更多信息时说 **“给我完整状态”**；需要机器可读结果时说 **“用 JSON 汇报 Agent Relay 状态”**。Agent 会调用只读报告，不会认领任务、刷新租约、创建事件或改写 `HANDOFF.md`。

默认汇报为简短状态摘要：

```text
Agent Relay report
Health: healthy
Project goal: 发布 v0.3.0
Active work: task-id · owner · docs/**
Blocked work: None
Last completed: 安装器和运行时测试通过
Completion caveats: None
Version state: v001; unsealed changes: 2 (git); storage: 18.4 KB
Environment: Pi · gpt-5.6 · shell, browser
Blockers: None
Next step: 创建 GitHub Release
Updated: 2026-08-28T09:00:00Z · event-id
```

| 健康状态 | 含义 |
| --- | --- |
| `healthy` | 状态、入口和租约一致 |
| `stale` | 状态可读，但租约过期或 HANDOFF 落后 |
| `degraded` | 必要文件、适配器或环境引用损坏/缺失 |
| `uninitialized` | 当前项目没有有效初始化 |

机器接口遵循 [`report.schema.json`](./skills/agent-relay/assets/report.schema.json)。

最近完成只包含完成的任务。项目目标优先展示明确的长期目标，短期任务和候选目标单独列出。过期租约会触发提醒，线上状态和验收结果仍需核对原始证据。

非 Git 项目可对比最新封存清单里的文件，并区分修改、缺失和未能检查；新文件和未封存文件不在比较范围内。Git 工作区变化与封存文件差异分别呈现。详情见[报告语义与覆盖范围](./skills/agent-relay/references/PROTOCOL.md#status-semantics)。

### 多项目盘点

对 Agent 说“只读检查这些本地项目的 Relay 状态”。安装器提供 `scripts/fleet_report.py`，支持重复传入 `--project` 或 `--root`；后者只检查指定目录及其直接子目录，不递归扫描家目录、不初始化项目、不执行各项目的运行脚本。

手动执行只读版本检查时，传入允许递归检查的项目目录。省略参数时使用[本机目录清单](./skills/agent-relay/references/OPERATIONS.md#shared-skill-update-checklist)。

```bash
python3 skills/agent-relay/scripts/check_updates.py --root ~/Projects
```

## 目标与动作

用自然语言增加或更新目标：

- **“把‘长期提供无障碍操作’记录为项目目标。”**
- **“把接口迁移目标标记为完成。”**
- **“暂停性能优化目标，当前先处理线上故障。”**

用户明确说出的目标标记为 `explicit`；Agent 推断的目标只能标记为 `candidate`。目标可完成、暂停或被替代，但不能覆盖当前用户请求。

任务、检查点、完成、目标变化、初始化和封版都使用“一事件一 JSON 文件”，避免多个 Agent 同时追加一个大日志。

## 多 Agent 协作

`checkpoint` 和 `finish` 都要显式传入 `start` 返回的 `--task-id`。运行时用稳定会话编号的摘要核对归属。没有会话编号时，如果启动时提供了 `--owner`，更新时也要提供相同标签。跨会话接手仍有效的任务须明确授权并使用 `takeover`。没有会话编号和负责人标签的旧任务只能核对任务编号。具体规则见[操作说明](./skills/agent-relay/references/OPERATIONS.md)。

对负责调度的 Agent 说：

> **先检查写范围冲突，再把 API 和文档任务分给不同 Agent；如果重叠就拆分任务或使用独立 worktree。**

```mermaid
flowchart LR
    A[Agent A 认领 src/api/**] --> C{Agent B 写范围重叠?}
    B[Agent B 准备开始] --> C
    C -- 否 --> D[允许并行]
    C -- 是 --> E[等待 / 拆任务 / 独立 worktree]
```

| 情况 | 处理 |
| --- | --- |
| 不同任务，写范围不重叠 | 允许并行 |
| 路径、glob 或字面前缀重叠 | 阻止第二个写入者 |
| 活跃任务租约过期 | 标记 `expired`，新任务可审计式接手 |
| 已完成任务再次更新 | 拒绝，避免重复完成事件 |
| 只读任务 | 直接查询，无需创建任务或事件 |
| 必须并行改同一模块 | 使用独立 Git worktree 后审查合并 |

锁保证面向同一台电脑的本地文件系统；不承诺跨机器、NFS、Dropbox 或网盘同步目录的强一致性。需要并行修改同一模块时，可让同仓库的多个 worktree 各自启用共享租约，但它们仍必须位于同一台机器。

## 版本封存

明确告诉 Agent 哪些内容现在可以交付：

> **这是最终交付版。请先预览封存范围，确认后封存 `dist/final.pdf`，标签写“客户交付”。**

普通交付原位更新。只有用户明确要求另外保留版本时才执行封存，范围不清楚时先确认具体文件。

封存结果位于 `.agent-relay/versions/v001/`、`v002/` 等目录，不会覆盖旧版本。每个复制文件记录大小和 SHA-256；完整性检查会检测篡改。Git 代码项目也可以只封存当前 `HEAD` 和工作区状态；Agent Relay 不会自动 commit。

默认单次 artifact 上限为 100 MiB，符号链接、项目根目录和 `.agent-relay/` 自身不能作为交付范围。

## 卸载与还原

### 保留历史的安全卸载

对 Agent 说：

> **卸载 Agent Relay。先预览，移除它添加的项目入口和运行时，保留目标、事件、版本和备份；说明会删除和保留什么，等我确认后执行。**

确认后，Agent 会删除 Relay 受管块、未被修改的 owned adapter 和未被修改的项目内运行时。用户修改过的适配文件或运行时会保留并单独报告，避免误删。

### 恢复到未安装 Relay 的结构

需要连历史数据和安装 Skill 一并清除时说：

> **彻底移除 Agent Relay，并把当前项目恢复到未安装 Relay 的结构。先预览；确认后卸载项目能力、删除 Relay 历史，并移除项目级 Skill。不要强删我修改过的适配文件，先报告冲突。**

Agent 应按顺序完成安全卸载、双重确认的历史清除，再根据当前 Harness 的安装记录移除项目级 Skill。只有用户明确要求时才移除全局 Skill。

> [!WARNING]
> 完全还原会永久删除 `.agent-relay/` 中的目标、事件、封存版本和备份。它只移除 Agent Relay 自己的安装痕迹，不会撤销各 Agent 已经对业务代码做出的修改。

## Agent / 自动化命令参考

下面是 Skill 和自动化集成调用的底层接口，不是用户必须记忆的操作流程。

| 接口 | 作用 | 是否修改状态 |
| --- | --- | --- |
| `init --dry-run` | 预览安装计划 | 否 |
| `init --yes` | 安装或更新项目能力 | 是 |
| `recall` | 按主题查找带出处的记录 | 否 |
| `decision` | 记录或查看决定及其替代关系 | 视子命令 |
| `takeover` | 授权后转交有效任务并记录原因 | 是 |
| `start` | 创建任务、环境快照和写入租约 | 是 |
| `checkpoint` | 保存接手点并续租 | 是 |
| `finish` | 完成/阻塞/取消任务并释放租约 | 是 |
| `goal` | 管理明确或候选目标 | 视子命令 |
| `report [--full\|--json]` | 快速汇报当前情况 | 否 |
| `status [--json]` | 展开规范状态 | 否 |
| `doctor [--json]` | 检查 Schema、入口、校验值和秘密模式 | 否 |
| `seal --yes` | 创建不可覆盖版本 | 是 |
| `uninstall --dry-run` | 预览卸载和保留范围 | 否 |
| `uninstall --yes` | 移除项目能力并保留历史 | 是 |
| `purge --yes --confirm <项目名>` | 永久删除 Relay 历史 | 是，破坏性 |

Agent 可从已安装的 [`SKILL.md`](./skills/agent-relay/SKILL.md) 获取完整调用顺序；自动化开发者可运行 `python3 .agent-relay/relay.py --help` 查看参数。

## 它会修改什么

### Skill 安装阶段

安装工具会把仓库中的 `skills/agent-relay/` 复制或链接到所选 Harness 的项目级或用户级 Skill 目录。具体位置由安装工具和 `--agent` / `--scope` 决定。

### `init` 阶段

始终创建或维护：

```text
project/
├── AGENTS.md
├── .agents/skills/agent-relay/SKILL.md
├── .gitignore
└── .agent-relay/
    ├── HANDOFF.md
    ├── relay.py
    ├── config.json
    ├── goals.json
    ├── tasks/
    ├── events/
    ├── versions/
    ├── environments/{shared,local}/
    ├── integrations/workbuddy/README.md
    ├── backups/
    └── runtime/
```

`auto` 或 `all` 还可能写入：

- `CLAUDE.md`、`GEMINI.md`、`CODEBUDDY.md`；
- `.cursor/rules/agent-relay.mdc`；
- `.github/copilot-instructions.md`；
- `.qoder/skills/`、`.trae/skills/`、`.codebuddy/skills/`、`.qwen/skills/`、`.kimi/skills/`；
- `.opencode/skills/`、`.cline/skills/`、`.pi/skills/`、`.windsurf/skills/`；
- `.roo/skills/`、`.kilocode/skills/`、`.continue/skills/`、`.kiro/skills/`、`.goose/skills/`、`.openhands/skills/`。

已有说明文件只插入以下边界块：

```text
<!-- agent-relay:start -->
...Agent Relay 管理内容...
<!-- agent-relay:end -->
```

如果被替换的文件与 Git 提交逐字节一致，则直接记录该提交。否则在 `.agent-relay/backups/previous/` 保留一份经过校验的滚动回退副本。暂存或未提交的改动以实际文件为准。旧备份、用户修改过的副本和手动定版均保留。

### 迁移与可选能力

使用新版安装器的 `migrate --dry-run` 预览旧格式升级。确认后，安装器更新运行时、入口与状态格式，刷新本机环境和交接，追加迁移事件。保留原有目标内容、任务、历史事件及定版。格式已经是 2 时，运行时更新请用 `init`。

生命周期 Hook 默认关闭，只在用户自己的运行器需要自动记录时启用；它不会修改任何 Harness 全局配置。跨 worktree 协调同样需要在该仓库的每个 worktree 中单独启用。

## 它不会做什么

Agent Relay 默认不会：

- 请求 `sudo` 或管理员权限；
- 安装后台服务、开机启动项或监听端口；
- 读取 Keychain、浏览器 Cookie、SSH 私钥内容或其他 Harness 私有聊天；
- 保存 Token、密码、Cookie、私钥、完整环境变量、完整对话或隐藏思维过程；
- 上传项目或 Relay 状态到 Agent Relay 服务器；
- 发送遥测；
- 自动 commit、push、创建 PR 或发布；
- 自动修改用户级 Harness、Shell、Git、SSH 或 MCP 配置；
- 覆盖现有非 Relay Skill、符号链接或已封版本；
- 扫描用户确认项目以外的文件。

模型提供商、Harness、GitHub、`npx skills` 和 `gh skill` 有各自的网络与遥测政策，不属于 Agent Relay。

## 隐私与安全

- Python 标准库实现，无运行时包依赖和网络请求。
- 所有项目写入使用临时文件、`fsync` 和原子改名。
- 敏感字段名、私钥块、常见 Token 前缀和赋值形式在落盘前脱敏。
- `doctor` 扫描共享状态中的私钥和常见 Token 模式。
- 共享环境和包含本机路径的 local 环境分开保存。
- 封版目录从不覆盖，卸载只删除内容哈希未变化的 owned adapter。
- `purge` 必须同时提供 `--yes --confirm <项目目录名>`。

详细威胁边界见 [Security and Privacy Reference](./skills/agent-relay/references/SECURITY.md)。

## Harness 兼容策略

“官方支持某种入口”“安装器能放入 Skill”“Agent Relay 已在真实产品中回归”是三件不同的事。本项目分别标注。

### 直接生成并由测试覆盖的入口

| 产品 / Harness | 入口 | 当前结论 |
| --- | --- | --- |
| Codex、Cursor、Copilot、Gemini CLI、Amp 等共享目录 Harness | `AGENTS.md` + `.agents/skills/` | 生成、幂等和 doctor 校验已测试 |
| Claude Code | `CLAUDE.md` → `AGENTS.md` | 适配文件生成已测试；真实加载依赖产品策略 |
| Gemini CLI | `GEMINI.md` → `AGENTS.md` | 适配文件生成已测试 |
| Cursor | `.cursor/rules/agent-relay.mdc` | always-on Rule 生成已测试 |
| GitHub Copilot | `.github/copilot-instructions.md` | 受管块生成已测试 |
| Qoder / Qoder CN | `.qoder/skills/` + `AGENTS.md` | 官方入口已核实；适配文件生成已测试 |
| TRAE Code / TraeWork | `.trae/skills/` + `AGENTS.md` | 官方入口已核实；本地/云端能力需分别验证 |
| CodeBuddy | `CODEBUDDY.md` + `.codebuddy/skills/` | 适配文件生成已测试 |
| Qwen Code | `.qwen/skills/` | 官方 Agent Skills 入口已核实 |
| Kimi Code CLI | `.kimi/skills/` + `.agents/skills/` | 官方 Agent Skills 入口已核实 |
| OpenCode、Cline、Pi | 各自 Skill 路径 + `AGENTS.md` | 适配文件生成已测试；Pi 通过 `npx skills` 实装测试 |

### 标准生态入口

`--adapters all` 还可以生成 Windsurf、Roo、Kilo、Continue、Kiro、Goose 和 OpenHands 的标准 Skill 路径。Aider、Factory Droid、Junie、Devin、Warp、Zed、Augment、Jules、Antigravity 等可继续使用 `AGENTS.md` 或通用 `.agents/skills/`，但不把“有生态路径”描述成完整产品回归。

### WorkBuddy 与手动模式

腾讯 WorkBuddy 的公开自定义 Skill 结构以 `skill.yml`、实现文件和 README 为主，但公开指南没有稳定字段级 Schema。安装器不生成猜测格式，只在 `.agent-relay/integrations/workbuddy/README.md` 提供安全桥接：授权单一项目文件夹，并只读调用 `relay report --json`。

通义灵码 IDE 与 Qoder CN CLI 分开识别。文心快码 Comate、CodeGeeX、CodeArts Snap、Fitten Code、iFlyCode 等未核实稳定项目 Skill 入口的产品保持手动交接模式，不声称自动加载。

完整路径和证据边界见 [Harness Adapter Reference](./skills/agent-relay/references/HARNESSES.md)。

## 测试与验证

当前测试覆盖：

- Agent Skills 目录和 frontmatter；
- dry-run 零写入；
- 幂等受管块和备份；
- minimal / auto / all 适配器；
- 任务租约、过期处理和写范围冲突；
- `report` 状态文件零变化；
- 目标生命周期；
- Schema 1 → 2 迁移（只读预览、零副作用、幂等、历史保留、备份）；
- 生命周期 Hook（默认关闭、字段白名单、输入上限、只解析不执行）；
- 跨 worktree 协调（同仓库双 worktree 冲突、认领一致性、注册表校验、退出清理）；
- 阻塞与完成分离、完成备注、明确目标排序、租约过期警告；
- Git/非 Git 封存差异、只读盘点、读取范围与未知结果；
- 升级备份、旧桥接更新和本地手改文件保护；
- 秘密脱敏和 doctor 扫描；
- artifact 封版、SHA-256 与篡改检测；
- 安全卸载和显式 purge；
- `npx skills` 本地发现与 Pi 目录实装。

```bash
python3 -m compileall -q skills/agent-relay/scripts tests
python3 -m unittest discover -s tests -v
DO_NOT_TRACK=1 npx --yes skills add . --list
```

GitHub Actions 在 Python 3.9、3.11 和 3.13 上运行同一测试套件。


## 限制

- 项目规则是模型上下文，不是系统级强制策略；不同 Agent 的遵从程度可能不同。
- 没有后台进程或全局 Hook 安装器；生命周期 Hook 默认关闭，只由用户自己的运行器或包装脚本显式调用。
- 语义封版由 Agent 判断；底层 `seal` 只接受明确参数，不自行分析聊天。
- Harness 适配文件通过测试不等于每个闭源产品都完成真实会话回归。
- 无法访问的跨应用聊天保持未知，不会自动恢复。
- 写范围冲突检测故意偏保守，复杂 glob 可能被视为冲突。
- 本地锁不保证跨机器或网络文件系统强一致；跨 worktree 协调只覆盖同一台机器上共享同一 Git 目录的 worktree。
- artifact 默认不提交 Git，且会占用本地磁盘。
- Skill 本身拥有 Agent 授予的执行能力；安装前仍需代码审查和 Harness 命令批准。

## FAQ

### 初始化后每次都要调用 Skill 吗？

不用。安装 Skill 只负责第一次 `init`。项目中的 `AGENTS.md`、项目级桥接 Skill、`HANDOFF.md` 和 `.agent-relay/relay.py` 维持后续能力。

### 可以不使用 Git 吗？

可以。没有 Git 时使用当前确认目录作为根；封版必须明确提供 artifact，Git 状态显示为 unavailable。

### 会自动提交和推送吗？

不会。除非当前用户请求明确要求，否则 Agent Relay 不执行 commit、push、PR 或发布。

### “可以了”一定自动封版吗？

不会。只有明确要求单独留版时才封存。

### 旧项目要做什么？

共享 Skill 可先对旧项目执行只读查询。需要新项目指令、决定写入和会话归属校验时，使用共享安装器预览并更新所选项目。

### 为什么 report 和 status 分开？

`report` 面向用户，固定输出当前情况；`status` 展开目标、任务、最近 10 条事件、版本和适配器；`doctor` 验证安装与完整性。

### 它会保存 MCP Token 或 SSH 私钥吗？

不会。Agent Relay 不读取私钥内容，不复制完整 MCP 配置或环境变量；敏感字段和常见 Token 形式在落盘前脱敏。跨 worktree 注册表只记录本机路径哈希、写入范围和租约时间，不记录文件内容。

### 多 Agent 如何避免撞文件？

每个修改任务先声明项目相对写范围。活跃租约重叠时第二个任务失败，需等待、拆分或使用独立 worktree。同一仓库的多个 worktree 各自执行一次 `worktree enable` 后共享租约，未启用的 worktree 继续使用自己的本地状态。

## 路线图

- [x] 主题检索、决定替代、任务归属与单份滚动回退（`v0.3.0`）
- [x] Agent Skills 标准目录和一次性安装 Skill
- [x] Python 标准库项目运行时
- [x] dry-run、幂等受管块、备份、原子写入和卸载
- [x] 目标、任务租约、事件、环境、快报和封版
- [x] 直接 Harness 适配器与 WorkBuddy 手动桥接
- [x] 测试矩阵、MIT License 和首个 `v0.1.0` Release
- [x] 可选生命周期 Hook，不静默修改全局配置（`v0.2.0`）
- [x] `v0.2` Schema 迁移与跨 worktree 协调增强（`v0.2.0`）
- [ ] 为已核实产品增加真实会话兼容回归记录

## 文档

- [Skill instructions](./skills/agent-relay/SKILL.md)
- [Protocol reference](./skills/agent-relay/references/PROTOCOL.md)
- [Harness reference](./skills/agent-relay/references/HARNESSES.md)
- [Security reference](./skills/agent-relay/references/SECURITY.md)
- [简化架构规格](./docs/agent-relay-simple.md)
- [可视化架构](./docs/agent-relay-simple.html)
- [Changelog](./CHANGELOG.md)
- [Contributing](./CONTRIBUTING.md)
- [Security policy](./SECURITY.md)

外部规范：[Agent Skills Specification](https://agentskills.io/specification) · [GitHub CLI Skill](https://cli.github.com/manual/gh_skill) · [npx skills](https://github.com/vercel-labs/skills) · [AGENTS.md](https://agents.md/)

## License

[MIT](./LICENSE) © 2026 [chopperH0824](https://github.com/chopperH0824)
