<p align="center">
  <a href="./README.md">简体中文</a> · <strong>English</strong>
</p>

<h1 align="center">Agent Relay</h1>

<p align="center"><strong>Let the next agent continue the project instead of asking everything again.</strong></p>

<p align="center">
  Install Agent Relay once to keep goals, active work, action records, instant reports, sealed versions, and multi-agent coordination inside the project.
</p>

<p align="center">
  <img src="./docs/demo.gif" alt="30-second Agent Relay demo from agent-managed Skill installation to project status report" width="900">
</p>

<p align="center">
  <a href="https://github.com/chopperH0824/agent-relay/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/chopperH0824/agent-relay/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/chopperH0824/agent-relay/releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/chopperH0824/agent-relay"></a>
  <a href="./LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-16a34a.svg"></a>
  <a href="https://github.com/chopperH0824/agent-relay/stargazers"><img alt="GitHub Stars" src="https://img.shields.io/github/stars/chopperH0824/agent-relay?style=flat"></a>
  <a href="https://agentskills.io"><img alt="Agent Skills compatible" src="https://img.shields.io/badge/Agent%20Skills-compatible-2563eb"></a>
</p>

[Latest release](https://github.com/chopperH0824/agent-relay/releases/latest) · [Natural-language use](#talk-to-the-agent) · [Uninstall and restore](#uninstall-and-restore) · [Visual architecture](./docs/agent-relay-simple.html) · [Protocol](./skills/agent-relay/references/PROTOCOL.md) · [Security boundary](./skills/agent-relay/references/SECURITY.md)

## Quick Start

Send this to your agent:

```text
Install and enable Agent Relay in this project: https://github.com/chopperH0824/agent-relay
```

Or install it yourself:

```bash
npx skills add chopperH0824/agent-relay --skill agent-relay
```

After a manual install, tell the agent:

> **Enable Agent Relay**

The agent reviews the Skill, identifies the current Harness, and previews the files it will write; you confirm once, then it initializes the project and runs its health check. Continue requesting work normally afterward. For a status update, just ask:

> **Where does this project stand?**

## Talk to the Agent

Users do not need to remember Relay commands. After installation, describe the intent in natural language:

- Continue work: **“Read the Agent Relay handoff, then continue implementing the export feature.”**
- Check status: **“Tell me where this project stands, what is blocked, and what comes next.”**
- Record a goal: **“Record ‘Complete v0.2’ as a long-term goal.”**
- Save a handoff point: **“Save the current handoff point with changed files, verification, and the next step.”**
- Coordinate agents: **“Check write-scope conflicts before splitting this work between two agents.”**
- Seal delivery: **“This is the final deliverable. Preview the scope, then seal `dist/final.pdf`.”**
- Check health: **“Check Agent Relay integrity, expired work, and sensitive-data warnings.”**
- Uninstall and restore: **“Uninstall Agent Relay and restore the project to a structure without Relay. Preview and explain every deletion and preservation first.”**

The agent translates intent into project-local operations. Historical goals provide context; the current request always has priority.

## Good Fit / Poor Fit

| Good fit | Poor fit |
| --- | --- |
| A project moves among Codex, Claude, Cursor, Pi, Qoder, TRAE, and other agents | A one-off conversation with no future handoff |
| You need an immediate answer to “where are we now?” | You want complete chat or hidden reasoning archives |
| Working drafts and delivered versions must remain distinct | You need a hosted project manager, team accounts, or remote database |
| Multiple agents may edit separate paths concurrently | You need strongly consistent locks across machines, NFS, or cloud-sync folders |
| The project itself should retain handoff capability | You expect project rules to bypass system, organization, or user policy |

> [!NOTE]
> **[v0.3.1](./docs/releases/v0.3.1.md)** During shared Skill updates, the agent checks approved projects before and after the change and flags older, newer, modified or unverifiable installations.

## What It Solves

Projects regularly move between models, desktop applications, and CLI agents. A new agent usually does not know:

- what the previous agent changed and verified;
- the current goal and next safe step;
- which version was delivered and which files are later drafts;
- which paths another agent is editing;
- which harness, model, or local capabilities supported earlier work;
- whether the current environment can reproduce that workflow.

Agent Relay keeps a small, explicit handoff layer inside the project so an agent reads operational facts before acting.

**Historical goals are reminders. The user's current explicit request always has priority.**

## Five Core Capabilities

| Capability | Automatic behavior | Problem addressed |
| --- | --- | --- |
| Handoff | Search decisions and checkpoints by topic after reading the handoff | The latest task may be unrelated to this conversation |
| Record | Save result, files, verification, and next step at task end | Actionable context disappears with the chat |
| Report | Emit a fixed current-state summary with `relay report` | Status requires reading all history |
| Seal | Preserve a separate `vNNN` archive only on explicit request | Ordinary deliveries can accumulate large copies |
| Coordinate | Detect task-lease and write-scope conflicts | Multiple agents edit the same path |

## Why One Installation Is Enough

The Skill installs a minimal capability into the project:

```mermaid
flowchart LR
    A[Install Agent Relay Skill] --> B[Run init once in target project]
    B --> C[Write project instructions and Skill entries]
    C --> D[Copy project-local relay.py]
    D --> E[Create HANDOFF and state]
    E --> F[Run doctor]
```

Future sessions use project entries instead of invoking the installer again:

```mermaid
flowchart LR
    A[New agent opens project] --> B[Load AGENTS / Skill / harness rule]
    B --> C[Read HANDOFF and report]
    C --> D[Claim task and write scopes]
    D --> E[Execute current request]
    E --> F[Finish and refresh handoff]
```

Agent Relay is not a daemon. It does not continuously consume CPU or listen on a port. The agent runs short commands when entering a project, starting work, checkpointing, finishing, and sealing.

## Installation

### Option A (recommended): let the agent install it

Use the message in [Quick Start](#quick-start). The agent should review [`SKILL.md`](./skills/agent-relay/SKILL.md) and the runtime before selecting the project-level entry for the current Harness. When it knows the Harness ID, it may add `--agent <id> --copy --yes` to `npx skills`; when detection is uncertain, it should preserve the installer's selection step instead of guessing a target directory.

This message explicitly authorizes installing Agent Relay, but the Harness may still request Shell-command approval. Project writes after installation still require Relay's dry-run and one confirmation; automatic installation does not bypass them.

### Option B: install manually in the current project

```bash
cd /path/to/project
npx skills add chopperH0824/agent-relay --skill agent-relay
```

The installer prompts for detected agents. You can target one explicitly:

```bash
DO_NOT_TRACK=1 npx skills add chopperH0824/agent-relay \
  --skill agent-relay \
  --agent codex \
  --copy \
  --yes
```

### Option C: global installer

Use the installer across multiple projects:

```bash
DO_NOT_TRACK=1 npx skills add chopperH0824/agent-relay \
  --skill agent-relay \
  --global
```

A global installation only makes the one-time installer discoverable. Each target project still requires one reviewed initialization.

### Option D: GitHub CLI

```bash
gh skill preview chopperH0824/agent-relay agent-relay
gh skill install chopperH0824/agent-relay agent-relay --scope user
```

Pin the supply-chain version to a release tag:

```bash
gh skill install chopperH0824/agent-relay agent-relay@v0.3.1 --scope user
```

`npx skills` is a third-party installer with anonymous telemetry; set `DO_NOT_TRACK=1` to disable it. `gh skill` requires GitHub CLI 2.90.0+ and is currently a preview feature. Review [`SKILL.md`](./skills/agent-relay/SKILL.md) and the runtime before installation.

## What Initialization Does

After installation, the user only needs to say:

> **Enable Agent Relay**

The agent follows a fixed safety sequence:

1. Confirm the project root and current Harness.
2. Run a read-only preview listing every create, modify, and skip path.
3. Explain managed blocks, backups, and adapter scope, then ask for one confirmation.
4. Apply the same plan, automatically matching Harness entries already present by default.
5. Run integrity checks and report the current state.

Adapter scope can also be requested in natural language:

- **“Install only the minimal universal entries.”** selects `minimal`.
- **“Automatically match the agents already used by this project.”** selects the default `auto` mode.
- **“Install entries for every supported Harness.”** selects `all`.

Repeating an unchanged setup leaves the handoff, events and recovery files alone. Existing user instructions and edited independent bridges are preserved.

### Update an existing project

Updating the global Skill does not automatically replace project-local runtimes. Tell the agent:

> **Update Agent Relay in this project, preserving its adapter scope and history. Preview the differences first.**

Review the listed changes and recovery path. The runtime must match its recorded checksum or a known legacy revision. Local runtime edits block replacement. Refresh only the requested projects. Their original tasks, events and seals remain intact.

## A new conversation about an earlier choice

> **Continue the panel interaction design. Why did we keep physical keys? Which choices were confirmed and what still needs testing?**

An agent following the Skill extracts terms from the request and looks across goals, tasks, every checkpoint and recorded decisions. Results include dates, status and source paths. Each task appears once. Verify the underlying evidence before treating a recorded completion as approval.

```bash
python3 .agent-relay/relay.py recall "Panel|Display" "interaction" --limit 5
python3 .agent-relay/relay.py recall --scope docs --since 2026-01-01 --json
python3 .agent-relay/relay.py decision add "Keep physical keys" --reason "Review confirmed glove use" --basis confirmed --topic "Panel" --topic "interaction"
python3 .agent-relay/relay.py decision list --history
```

Choices default to `proposed`. Reserve `confirmed` for explicit approval. Link project files with `--evidence` and retire an older choice with `--supersedes` followed by its event ID. Store personal preferences in trusted user-level instructions. Each query reads a single project. For an authorized summary across projects, call the reader separately for each approved root.

**Search before upgrading.** From the new shared Skill directory, search 0.1.x and 0.2.x history without installing or migrating anything. Refresh a project's runtime to use new write commands and session checks.

```bash
python3 scripts/relay.py recall --project-root "/path/to/project" "Panel" "interaction"
```

## Daily Use

Continue describing work normally; users do not need to call Relay lifecycle commands. For example:

> **Read the project handoff, then implement the export endpoint without touching files another agent is editing.**

Project entries guide the agent to claim the task, capture the environment, and declare write scope in the background. Before pausing long work or changing agents, say:

> **Save the current handoff point with completed work, changed files, verification, and the next step.**

At completion, the agent records the result, verification, and next step, releases the write scope, and refreshes `HANDOFF.md`. Records contain operational facts only, never complete chats or hidden reasoning.

## Instant Status Report

Ask the agent directly:

> **Where does this project stand?**

Say **“Give me the full status”** for more detail, or **“Report Agent Relay status as JSON”** for a machine-readable result. The agent calls the read-only report, which does not claim work, renew leases, create events, or rewrite `HANDOFF.md`.

The default report is a concise status summary:

```text
Agent Relay report
Health: healthy
Project goal: Publish v0.3.0
Active work: task-id · owner · docs/**
Blocked work: None
Last completed: Installer and runtime tests passed
Completion caveats: None
Version state: v001; unsealed changes: 2 (git); storage: 18.4 KB
Environment: Pi · gpt-5.6 · shell, browser
Blockers: None
Next step: Create the GitHub Release
Updated: 2026-08-28T09:00:00Z · event-id
```

| Health | Meaning |
| --- | --- |
| `healthy` | State, entries, and leases are consistent |
| `stale` | State is readable, but a lease expired or HANDOFF trails the latest event |
| `degraded` | Required state, adapter, or environment reference is invalid or missing |
| `uninitialized` | No valid initialization exists in the project |

The machine contract follows [`report.schema.json`](./skills/agent-relay/assets/report.schema.json).

Only completed tasks contribute to the last completion. The main goal is the active explicit long-term goal. Short-term goals and candidates are listed separately. Verify acceptance, frozen requirements and live status at the source.

Non-Git reports compare files selected in the latest seal and distinguish changed, missing, and unchecked paths. New or unselected files are outside coverage. Git working-tree changes and sealed-artifact drift are separate evidence. See [status semantics and coverage](./skills/agent-relay/references/PROTOCOL.md#status-semantics).

### Audit several projects

Ask the agent to inspect approved local projects read-only. The installer includes `scripts/fleet_report.py` with repeatable `--project` and `--root` options. A root scan covers that directory and immediate children only: no recursive home scan, initialization, or execution of project-local runtimes.

For a manual read-only check, supply an approved directory to search recursively. Omit arguments to use the [local inventory](./skills/agent-relay/references/OPERATIONS.md#shared-skill-update-checklist).

```bash
python3 skills/agent-relay/scripts/check_updates.py --root ~/Projects
```

## Goals and Events

Add or update goals in natural language:

- **“Record ‘Complete v0.2’ as a long-term goal.”**
- **“Mark the API migration goal complete.”**
- **“Pause performance optimization; handle the production incident first.”**

User-stated goals are `explicit`; agent-inferred goals are only `candidate`. Goals can complete, pause, or be superseded, but they never override the current request.

Task starts, checkpoints, finishes, goal changes, initialization, and sealing each use one JSON file per event. Agents never append concurrently to one large log.

## Multi-Agent Coordination

Pass the `--task-id` returned by `start` to every `checkpoint` and `finish`. A stable session ID is checked by digest. If a task started with a named owner but no session ID, repeat the same `--owner` on updates. Unbound anonymous and older tasks only have their ID as a check. A coordinated change of ownership requires `takeover`. See [operations](./skills/agent-relay/references/OPERATIONS.md).

Tell the coordinating agent:

> **Check write-scope conflicts before splitting API and documentation work between agents. If scopes overlap, split the task or use separate worktrees.**

```mermaid
flowchart LR
    A[Agent A claims src/api/**] --> C{Does Agent B overlap?}
    B[Agent B prepares work] --> C
    C -- No --> D[Run in parallel]
    C -- Yes --> E[Wait / split / separate worktree]
```

| Situation | Behavior |
| --- | --- |
| Different tasks with disjoint writes | Run concurrently |
| Exact paths, globs, or literal prefixes overlap | Reject the second writer |
| Active lease expires | Mark it `expired`; allow an audited new task |
| A finished task is updated again | Reject duplicate completion |
| Read-only work | No write scope is required |
| Same module must change concurrently | Use separate Git worktrees, then review and merge |

Locks target a same-machine local filesystem. They do not promise cross-machine, NFS, Dropbox, or cloud-sync consistency. Worktrees of one repository can opt in to shared leases, but they must still live on the same machine.

## Version Sealing

Tell the agent exactly what is ready to deliver:

> **This is the final deliverable. Preview the seal scope, then seal `dist/final.pdf` with the label “Client delivery.”**

Keep ordinary deliveries in place. Only seal a separately requested version. If the scope of that request is unclear, identify the exact deliverables before copying them.

Results live under `.agent-relay/versions/v001/`, `v002/`, and so on and never overwrite older versions. Every copied file records its byte size and SHA-256; integrity checks detect tampering. A Git code project may seal only the current `HEAD` and worktree state. Agent Relay does not commit automatically.

The default artifact limit is 100 MiB. Symlinks, the project root, and `.agent-relay/` itself cannot be selected as deliverables.

## Uninstall and Restore

### Safe uninstall that preserves history

Tell the agent:

> **Uninstall Agent Relay. Preview first; remove its project entries and runtime while preserving goals, events, versions, and backups. Explain every deletion and preservation, then wait for my confirmation.**

After confirmation, the agent removes Relay managed blocks, unchanged owned adapters, and the unchanged project runtime. Locally edited adapters and runtimes are preserved and reported separately to prevent accidental deletion.

### Restore a structure without Relay

To remove history and the installed Skill as well, say:

> **Remove Agent Relay completely and restore this project to a structure without Relay. Preview first; after confirmation, uninstall project capability, delete Relay history, and remove the project-level Skill. Do not force-delete adapters I changed; report conflicts first.**

The agent should perform the safe uninstall, the doubly confirmed history purge, and then remove the project-level Skill according to the current Harness installation record. It removes a global Skill only when the user explicitly requests that scope.

> [!WARNING]
> A complete restore permanently deletes goals, events, sealed versions, and backups under `.agent-relay/`. It removes Agent Relay's own installation footprint; it does not undo business-code changes previously made by agents.

## Agent / Automation Command Reference

These are underlying interfaces called by the Skill and automation integrations, not commands users must memorize.

| Interface | Purpose | Mutates state? |
| --- | --- | --- |
| `init --dry-run` | Preview installation | No |
| `init --yes` | Install or update project capability | Yes |
| `recall` | Search local project history with citations | No |
| `decision` | Record or list choices and replacements | Depends on subcommand |
| `takeover` | Transfer a live task with a recorded reason | Yes |
| `start` | Create task, environment snapshot, and write lease | Yes |
| `checkpoint` | Save a handoff point and renew the lease | Yes |
| `finish` | Complete, block, or cancel work and release the lease | Yes |
| `goal` | Manage explicit or candidate goals | Depends on subcommand |
| `report [--full\|--json]` | Summarize the current project | No |
| `status [--json]` | Show canonical state | No |
| `doctor [--json]` | Check schema, entries, hashes, and secret patterns | No |
| `seal --yes` | Create a non-overwriting version | Yes |
| `uninstall --dry-run` | Preview uninstall and preservation scope | No |
| `uninstall --yes` | Remove project capability and preserve history | Yes |
| `purge --yes --confirm <project>` | Permanently delete Relay history | Yes, destructive |

Agents can read the installed [`SKILL.md`](./skills/agent-relay/SKILL.md) for the complete call sequence. Automation developers can run `python3 .agent-relay/relay.py --help` for every option.

## Files and Computer Changes

### Skill installation

The installer copies or links `skills/agent-relay/` into the selected harness's project or user Skill directory. The exact destination is controlled by the installer and its `--agent` / `--scope` options.

### Project initialization

Always created or maintained:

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

`auto` or `all` may also write:

- `CLAUDE.md`, `GEMINI.md`, and `CODEBUDDY.md`;
- `.cursor/rules/agent-relay.mdc`;
- `.github/copilot-instructions.md`;
- `.qoder/skills/`, `.trae/skills/`, `.codebuddy/skills/`, `.qwen/skills/`, and `.kimi/skills/`;
- `.opencode/skills/`, `.cline/skills/`, `.pi/skills/`, and `.windsurf/skills/`;
- `.roo/skills/`, `.kilocode/skills/`, `.continue/skills/`, `.kiro/skills/`, `.goose/skills/`, and `.openhands/skills/`.

Existing instruction files receive only this bounded block:

```text
<!-- agent-relay:start -->
...Agent Relay managed content...
<!-- agent-relay:end -->
```

When all files being replaced match their committed Git blobs and executable bits, record that commit. Otherwise verify one private snapshot in `.agent-relay/backups/previous/`. Staged and uncommitted edits must match the original Git commit to qualify. Existing historical archives and altered recovery sets are protected.

### Migration and opt-in features

Preview a schema 1 upgrade with the new installer’s `migrate --dry-run`. After approval it refreshes the runtime, project entries, state format, local environment and handoff, and appends a migration event. Original goal entries, task files, events and seals remain intact. Use `init` to refresh a schema 2 project.

Lifecycle hooks are off by default and change no harness configuration; enable them only when the user's own runner should record work automatically. Cross-worktree coordination must be enabled separately in every worktree of the repository that should participate.

## What It Does Not Do

By default, Agent Relay does not:

- request `sudo` or administrator privileges;
- install a daemon, startup item, or listening port;
- read Keychain, browser cookies, SSH private-key contents, or private chats from another harness;
- store tokens, passwords, cookies, private keys, complete environment variables, full chats, or hidden reasoning;
- upload projects or Relay state to an Agent Relay service;
- send telemetry;
- commit, push, open a PR, or publish automatically;
- modify user-level harness, shell, Git, SSH, or MCP configuration automatically;
- overwrite an existing non-Relay Skill, symlink, or sealed version;
- scan outside the confirmed project root.

Model providers, harnesses, GitHub, `npx skills`, and `gh skill` have their own network and telemetry policies.

## Privacy and Security

- Python standard-library runtime with no package dependency or runtime network call.
- Temporary-file, `fsync`, and atomic-rename writes for project state.
- Redaction of sensitive field names, private-key blocks, common token prefixes, and assignment forms before persistence.
- `doctor` scans shared state for private keys and common token patterns.
- Shareable environment facts remain separate from local machine paths.
- Sealed directories never overwrite; uninstall deletes an owned adapter only when its content hash remains unchanged.
- `purge` requires `--yes --confirm <project-directory-name>` together.

Read the full [Security and Privacy Reference](./skills/agent-relay/references/SECURITY.md).

## Harness Compatibility

“An official entry exists,” “an installer can place a Skill,” and “Agent Relay passed a live product test” are different claims. This repository labels them separately.

### Entries generated and covered by tests

| Product / harness | Entry | Current conclusion |
| --- | --- | --- |
| Codex, Cursor, Copilot, Gemini CLI, Amp, and shared-directory hosts | `AGENTS.md` + `.agents/skills/` | Generation, idempotency, and doctor checks tested |
| Claude Code | `CLAUDE.md` → `AGENTS.md` | Adapter generation tested; live loading depends on product policy |
| Gemini CLI | `GEMINI.md` → `AGENTS.md` | Adapter generation tested |
| Cursor | `.cursor/rules/agent-relay.mdc` | always-on Rule generation tested |
| GitHub Copilot | `.github/copilot-instructions.md` | Managed-block generation tested |
| Qoder / Qoder CN | `.qoder/skills/` + `AGENTS.md` | Official entry verified; adapter generation tested |
| TRAE Code / TraeWork | `.trae/skills/` + `AGENTS.md` | Official entry verified; local/cloud capability must be checked separately |
| CodeBuddy | `CODEBUDDY.md` + `.codebuddy/skills/` | Adapter generation tested |
| Qwen Code | `.qwen/skills/` | Official Agent Skills entry verified |
| Kimi Code CLI | `.kimi/skills/` + `.agents/skills/` | Official Agent Skills entry verified |
| OpenCode, Cline, Pi | Native Skill paths + `AGENTS.md` | Adapter generation tested; Pi installed through `npx skills` in an end-to-end check |

### Standard ecosystem entries

`--adapters all` also generates standard paths for Windsurf, Roo, Kilo, Continue, Kiro, Goose, and OpenHands. Aider, Factory Droid, Junie, Devin, Warp, Zed, Augment, Jules, and Antigravity can continue through `AGENTS.md` or universal `.agents/skills/`, but does not call an ecosystem path a complete product regression.

### WorkBuddy and manual mode

Tencent WorkBuddy documents custom Skills based on `skill.yml`, implementation files, and a README, but its public guide does not expose a stable field-level schema. The installer does not invent one. `.agent-relay/integrations/workbuddy/README.md` instead describes a safe bridge: authorize one project folder and call `relay report --json` read-only.

Alibaba Lingma IDE remains distinct from Qoder CN CLI. Baidu Comate, CodeGeeX, CodeArts Snap, Fitten Code, and iFlyCode remain manual handoff targets until a stable official project Skill entry is verified.

See [Harness Adapter Reference](./skills/agent-relay/references/HARNESSES.md) for paths and evidence boundaries.

## Tests and Verification

Current coverage includes:

- Agent Skills directory and frontmatter;
- zero-write dry-run;
- idempotent managed blocks and backups;
- minimal, auto, and all adapters;
- task leases, expiry, and write-scope conflicts;
- zero state-file changes from `report`;
- goal lifecycle;
- blocked/completed separation, completion caveats, explicit-goal ordering, and expired-lease warnings;
- Git/non-Git artifact drift, read-only fleet audits, bounded reads, and unknown results;
- upgrade backups, owned-bridge refresh, and local-edit preservation;
- secret redaction and doctor scan;
- artifact sealing, SHA-256, and tamper detection;
- safe uninstall and explicit purge;
- local `npx skills` discovery and Pi-directory installation.

```bash
python3 -m compileall -q skills/agent-relay/scripts tests
python3 -m unittest discover -s tests -v
DO_NOT_TRACK=1 npx --yes skills add . --list
```

GitHub Actions runs the same suite on Python 3.9, 3.11, and 3.13.


## Limitations

- Project rules are model context, not system enforcement; adherence differs among agents.
- There is no daemon or global hook installer. Lifecycle hooks are off by default and run only when the user's own runner or wrapper calls them explicitly.
- The agent interprets finalization semantics; the underlying `seal` command only accepts explicit parameters.
- Passing adapter tests does not mean every closed-source harness has completed a live-session regression.
- Inaccessible cross-application chats remain unknown.
- Write-scope conflict detection is deliberately conservative; complex globs may conflict.
- Local locks do not guarantee cross-machine or network-filesystem consistency.
- Artifacts are Git-ignored by default and consume local disk space.
- Skills execute with permissions granted by the agent; source review and normal command approval remain necessary.

## FAQ

### Must I invoke the Skill in every session?

No. The installed Skill performs the first `init`. `AGENTS.md`, the project bridge Skill, `HANDOFF.md`, and `.agent-relay/relay.py` retain capability afterward.

### Does it work without Git?

Yes. The confirmed current directory becomes the root. Sealing requires explicit artifacts, and Git state appears unavailable.

### Will it commit or push automatically?

No. It does not commit, push, open a PR, or publish unless the current user explicitly asks.

### Does “looks good” always seal a version?

No. Preserve an additional copy only when the user explicitly requests it.

### Why are report and status separate?

`report` is a fixed user-facing summary. `status` exposes goals, tasks, the latest ten events, versions and adapters. `doctor` verifies installation and integrity.

### Does it store MCP tokens or SSH private keys?

No. Agent Relay does not read private-key contents or copy complete MCP configuration and environment variables. Sensitive fields and common token forms are redacted before persistence. The cross-worktree registry records only local path hashes, write scopes, and lease times, never file contents.

### How do agents avoid editing the same file?

Every modifying task declares project-relative write scopes. A second overlapping active lease fails; agents must wait, split work, or use a separate worktree. Worktrees of one repository share leases after each runs `worktree enable`; a worktree that never opts in keeps its own local state.

## Roadmap

- [x] Topic recall, decision history, session ownership and rolling recovery (`v0.3.0`)
- [x] Agent Skills standard layout and one-time installer Skill
- [x] Python standard-library project runtime
- [x] Dry-run, idempotent managed blocks, backups, atomic writes, and uninstall
- [x] Goals, task leases, events, environments, reports, and version sealing
- [x] Direct harness adapters and safe WorkBuddy manual bridge
- [x] Test matrix, MIT License, and first `v0.1.0` Release
- [x] Opt-in lifecycle hooks without silent global configuration changes (`v0.2.0`)
- [x] `v0.2` schema migration and cross-worktree coordination (`v0.2.0`)
- [ ] Add recorded live-session compatibility results for verified products

## Documentation

- [Skill instructions](./skills/agent-relay/SKILL.md)
- [Protocol reference](./skills/agent-relay/references/PROTOCOL.md)
- [Harness reference](./skills/agent-relay/references/HARNESSES.md)
- [Security reference](./skills/agent-relay/references/SECURITY.md)
- [Simplified architecture](./docs/agent-relay-simple.md)
- [Visual architecture](./docs/agent-relay-simple.html)
- [Changelog](./CHANGELOG.md)
- [Contributing](./CONTRIBUTING.md)
- [Security policy](./SECURITY.md)

External standards: [Agent Skills Specification](https://agentskills.io/specification) · [GitHub CLI Skill](https://cli.github.com/manual/gh_skill) · [npx skills](https://github.com/vercel-labs/skills) · [AGENTS.md](https://agents.md/)

## License

[MIT](./LICENSE) © 2026 [chopperH0824](https://github.com/chopperH0824)
