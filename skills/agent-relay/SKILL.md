---
name: agent-relay
description: Installs and operates durable project-level handoff, goal, task, status, environment, and sealed-version state across AI coding agents. Use when the user asks to install, enable, set up, uninstall, or restore Agent Relay; when entering a Relay-enabled project; when handing work between agents, checking project status, coordinating concurrent edits, or finalizing deliverables.
license: MIT
metadata:
  author: chopperH0824
  version: "0.2.0"
  homepage: https://github.com/chopperH0824/agent-relay
---

# Agent Relay

Agent Relay is a one-time project installer plus a project-local runtime. After initialization, the target project retains the capability through `.agent-relay/`, `AGENTS.md`, and thin harness adapters. Do not ask the user to invoke this installer again for normal project work.

The user's current explicit request or parent-assigned task always overrides stored goals and historical next steps.

## Keep the assigned task primary

- Relay setup and preflight are supporting steps, not the deliverable. After any approved setup or read-only preflight, continue the original task in the same turn; do not reply only with initialization or status when implementation, analysis, review, or testing was assigned.
- Choose the mode before running commands: explicit Relay setup/maintenance uses the relevant procedure below; ordinary or delegated work uses existing project state only. Loading this Skill, entering a project, or receiving a subagent assignment is not authorization to install, repair, migrate, or enable Relay features.
- If Relay is absent and setup was not requested, do not run `init` or ask for setup approval. Continue the assigned task without Relay unless project policy explicitly requires coordination before writes; in that case, pause affected writes and report the precise blocker to the caller. Do not install in a temporary worktree just because a parent project uses Relay.
- A delegated subagent keeps its caller's objective, scope, read-only restrictions, and return format. Read relevant existing handoff context, then do the assigned work. Read-only analysis/review must not create Relay tasks, checkpoints, events, or completion records.
- A native harness task ID is not a Relay task ID. Do not adopt, checkpoint, or finish a parent's Relay task, or treat a parent's lease as your own. For modifying work, coordinate scoped ownership with the caller; respect live conflicts and return the exact conflict instead of looping through setup or bypassing it. Use `checkpoint` and `finish` only for your own explicitly claimed Relay task and always pass its explicit `--task-id`.
- If Relay is unavailable, invalid, or needs migration, do not repair it as a side task. Continue safe read-only work; pause writes whose required coordination cannot be established. Return completed work and the actual blocker, never claim the requested task is complete merely because Relay is healthy.

## Handle a one-line setup request

Treat "Install and enable Agent Relay", "Enable Agent Relay", "Set up Agent Relay", and equivalent wording in the user's language as a complete request to begin standard setup in the current project. Do not ask the user to restate dry-run flags, adapter names, doctor steps, or command syntax.

When an agent has just installed this Skill in response to the same user message, continue directly with project discovery; do not ask the user to repeat an enable or setup request.

Use `--adapters auto` unless the user requests a different scope. The short request authorizes project discovery and the read-only dry-run. Show the resulting write plan and ask one concise yes-or-no confirmation before applying it. Ask additional questions only when the project root is ambiguous, the plan finds a safety conflict, or the user requests nondefault behavior.

## Locate the runtime

Resolve paths relative to this Skill directory:

```text
scripts/relay.py
```

Use Python 3.9 or newer. Do not install Python packages; the runtime uses only the standard library.

## Initialize only for an explicit setup request

This procedure applies only when the user explicitly requested Relay installation or setup. For ordinary or delegated work, follow **Keep the assigned task primary** instead.

1. Determine the user-approved target project root. Prefer its Git root; otherwise use the current folder.
   Respect an existing project opt-out or alternative handoff protocol. A status audit alone does not authorize installing Relay.
2. If `<project>/.agent-relay/config.json` exists and has `"installed": true`, do not initialize again unless the user asks to repair, update, or change adapters. Follow the existing project's `AGENTS.md` and `.agent-relay/HANDOFF.md` instead.
3. If Agent Relay is absent, run a dry-run from this Skill directory:

```bash
python3 scripts/relay.py init --project-root "/absolute/project/path" --dry-run --adapters auto
```

4. Show the user the complete create/modify/skip plan concisely. Explain that existing instruction files receive bounded managed blocks and are backed up before modification.
5. Ask once for approval of the displayed plan. Skip this confirmation only when the current user message explicitly approves applying that displayed scope or asks you to proceed without another prompt.
6. Apply the reviewed plan with the same options plus `--yes`:

```bash
python3 scripts/relay.py init --project-root "/absolute/project/path" --adapters auto --yes
```

7. Run the installed runtime's doctor and report:

```bash
python3 "/absolute/project/path/.agent-relay/relay.py" doctor
python3 "/absolute/project/path/.agent-relay/relay.py" report
```

8. Report every created or modified path, adapter skips, and doctor failures concisely. If setup was the only request, summarize it; if the same request also assigned substantive work, continue that work now instead of ending with a setup report.

## Update an existing installation

Updating this installer does not update project-local copies. For an explicitly requested project update, run this installer's `init --dry-run --project-root ...` with the project's existing adapter mode, review the plan, then apply the same options with `--yes` within the approved scope. Do not bulk-refresh other projects.

Known legacy runtimes and unchanged recorded runtimes can be upgraded. Unknown or edited runtimes produce a conflict before writes; inspect the difference and preserve local changes instead of bypassing the checksum. Upgrades back up the runtime, config, handoff, and changed adapters. Unchanged owned bridges are refreshed; locally edited ones are retained and reported.

Schema `1` state (v0.1.x) stays readable by the new runtime but accepts no writes until migrated. For an approved project update, run `migrate --dry-run`, review the preserved history and backup paths, then `migrate --yes`. Migration rewrites `config.json` and `goals.json` schema markers only; goals, tasks, events, sealed versions, and environments are preserved and the previous config is backed up.

## Choose adapters

- `--adapters minimal`: create `AGENTS.md`, the universal `.agents/skills/agent-relay/` bridge, and managed `.gitignore` entries.
- `--adapters auto`: install the minimal set and add adapters for harness directories or instruction files already detected in the project. This is the default.
- `--adapters all`: install all direct adapters, including Claude, Gemini, Cursor, Copilot, CodeBuddy, Qoder, TRAE, Qwen Code, Kimi Code CLI, OpenCode, Cline, Pi, Windsurf, Roo, Kilo, Continue, Kiro, Goose, and OpenHands paths.

Use `all` only when the user prefers broad future portability and accepts the additional small adapter files. WorkBuddy uses a different `skill.yml` ecosystem and is documented as a manual bridge; do not describe it as a standard `SKILL.md` adapter.

See [the harness reference](references/HARNESSES.md) for path and evidence details.

## Operate an initialized project

When project instructions activate Agent Relay, use the installed project runtime, not this installer copy.

### Enter and inspect

Read `.agent-relay/HANDOFF.md`, then run:

```bash
python3 .agent-relay/relay.py report
```

`report` is read-only. It must not create events, claim tasks, refresh leases, or rewrite the handoff.

Read referenced project decisions, freeze rules, and delivery evidence when relevant to the request. Relay health describes record integrity/freshness, not product completion, user approval, deployment, or the live state of a browser or service. Verify external state separately when it matters; report inaccessible evidence as unknown.

Keep `blocked_work`, the last completed result, and `completion_caveats` distinct. A blocked or cancelled task is not completed. Caveats are recorded context, not proof that a problem is still open or has been resolved.

For version comparisons, inspect `drift_basis`: Git entries describe working-tree changes; artifact comparison covers only the latest seal's selected files. An unchanged subset does not establish that the whole project matches the seal, and unchecked files are unknown.

### Claim work before editing

```bash
python3 .agent-relay/relay.py start \
  --title "Concise task title" \
  --owner "harness:session" \
  --scope "src/**" \
  --scope "tests/**"
```

Declare only intended writes in one `start` call with repeated `--scope` options and retain its returned task ID for every later lifecycle command. Read-only analysis/review does not need a Relay task and must not run `start`, `checkpoint`, or `finish` under a no-write assignment; scope-free `start` still mutates Relay state. Never implicitly select or finish a parent's task. Pass safe harness, model, and capability names with `--harness`, `--model`, and repeated `--capability` when known; never pass configuration values or credentials. If an active lease overlaps, do not bypass it: wait, split the work, coordinate with the owner, or use an isolated Git worktree. Separate worktrees of the same repository share leases only after each one opts in with `worktree enable`; an unregistered worktree keeps its own local state.

If a lease expired, run `doctor` to inspect it and start a replacement task with the relevant predecessor ID in its operational summary. `start` marks expired active tasks as expired and records their IDs. Do not hand-edit task JSON to renew or complete old work.

### Save a checkpoint

```bash
python3 .agent-relay/relay.py checkpoint \
  --task-id "task-id" \
  --summary "Operational progress" \
  --changed "src/file.py" \
  --verify "Focused test passed" \
  --next-step "One safe continuation step"
```

### Finish or block work

```bash
python3 .agent-relay/relay.py finish \
  --task-id "task-id" \
  --result "Concise result" \
  --changed "src/file.py" \
  --verify "Test command passed" \
  --next-step "Next action"
```

For blocked work, add `--status blocked --blocker "Reason"`. Record operational facts only: the problem, actions, files, verification, blockers, and next step. Never record hidden chain-of-thought or full conversations.

### Track goals

Store user-stated goals as `explicit`. Store agent-inferred goals only as `candidate`.

```bash
python3 .agent-relay/relay.py goal add "Goal text" --kind explicit --scope long-term
python3 .agent-relay/relay.py goal list
python3 .agent-relay/relay.py goal update "goal-id" --status completed
```

Goals are reminders, not mandates. Never reject the current request because it differs from historical goals.

The summary uses the most recently updated active explicit goal; other active goals remain visible, and candidates are never silently promoted. Do not automatically complete old goals solely to tidy the summary.

### Optional lifecycle hooks

Lifecycle hooks are off by default and change no harness configuration. When the user wants an agent runner or wrapper to record work automatically rather than call commands directly, run `hooks enable --dry-run`, review the plan, then `hooks enable --yes`. A wrapper then calls `hook <event>` with a bounded JSON object on stdin:

```bash
echo '{"title":"Fix login","scopes":["src/**"]}' | python3 .agent-relay/relay.py hook before-write
echo '{"task_id":"task-id","summary":"Root cause found"}' | python3 .agent-relay/relay.py hook checkpoint
echo '{"task_id":"task-id","result":"Fixed","status":"completed"}' | python3 .agent-relay/relay.py hook task-finish
```

`session-start` and `session-end` accept no input and return the current report. Unknown fields, oversized input, and invalid statuses are rejected without writing. Hooks are optional convenience, not a substitute for the explicit commands above.

### Coordinate concurrent worktrees

Cross-worktree leases are opt-in per worktree because shared state moves into the repository's common Git directory. Preview with `worktree enable --dry-run`, then apply with `worktree enable --yes` in every worktree that should participate. `worktree status` shows the mode and other active claims; `worktree disable` requires no active local claims. Only same-machine worktrees of one repository share claims; machine-wide or cross-host locking is not provided.

### Audit several local projects

Run the trusted installer helper against user-approved paths:

```bash
python3 scripts/fleet_report.py --root "/absolute/project-parent" --json
python3 scripts/fleet_report.py --project "/absolute/project" --json
```

Both options are repeatable. `--root` checks itself and its immediate children only, without recursive home-directory scanning. The helper reads project state with this Skill's code, does not execute each project's runtime, and does not initialize or refresh projects. It reports the installed version separately from the audit reader's diagnostics. Use the protocol reference for field and coverage details.

### Seal a final version

Only seal when the user's full conversational meaning clearly requests a final version or immediate delivery. If scope is ambiguous, ask which files are deliverables.

First preview:

```bash
python3 .agent-relay/relay.py seal --artifact "dist/output.pdf" --dry-run
```

Then seal the confirmed scope:

```bash
python3 .agent-relay/relay.py seal \
  --artifact "dist/output.pdf" \
  --label "Client delivery" \
  --summary "Approved final output" \
  --yes
```

Sealing never overwrites an existing version. It records SHA-256 for copied artifacts. In a Git repository, a manifest-only code version may omit `--artifact` and record the current Git reference without committing.

## Handle natural-language uninstall and restore requests

Treat requests to uninstall, remove, or restore a project without Agent Relay as lifecycle operations; do not ask the user to translate them into commands.

For a safe uninstall that preserves history:

1. Run the installed runtime's `uninstall --dry-run`.
2. Show every managed entry that will be removed and every history or locally modified file that will be preserved.
3. Ask one concise confirmation, then run `uninstall --yes`.
4. Report preserved Relay history and any adapter that could not be removed safely.

For a complete restore to a structure without Relay:

1. Preview the safe uninstall and the permanent history purge together.
2. State explicitly that goals, events, sealed versions, and backups under `.agent-relay/` will be permanently deleted, while unrelated source-code changes will not be reverted.
3. After explicit confirmation, run the safe uninstall, then use this installer Skill's `scripts/relay.py purge` with the required project-name confirmation.
4. Remove the project-level installer Skill according to the active Harness installation record as the final step. Remove a global Skill only when the user explicitly requests global scope.
5. Never force-delete a locally modified adapter; preserve it and report the conflict.

A request to "restore the project" means removing Agent Relay's installation footprint. It does not authorize reverting business files changed during normal agent work.

## Diagnose, uninstall, and purge

```bash
python3 .agent-relay/relay.py doctor
python3 .agent-relay/relay.py status --json
python3 .agent-relay/relay.py uninstall --dry-run
python3 .agent-relay/relay.py uninstall --yes
```

Uninstall removes only managed entry points and the runtime when unchanged. It preserves goals, events, versions, and backups. Locally edited owned adapters are preserved and reported. Uninstall also leaves shared worktree coordination first; it refuses to proceed if active local claims would otherwise leak into other worktrees.

Permanent deletion requires both explicit flags and the project directory name:

```bash
python3 scripts/relay.py purge \
  --project-root "/absolute/project/path" \
  --yes \
  --confirm "project-directory-name"
```

Read [the protocol reference](references/PROTOCOL.md) for state files and command contracts, and [the security reference](references/SECURITY.md) before changing persistence or scan behavior.

## Non-negotiable safety rules

- Keep all writes inside the confirmed project root. Refuse symlinks or paths that escape it.
- Never persist tokens, passwords, cookies, private keys, complete environment variables, credentials, hidden reasoning, or full chat logs.
- Do not request `sudo`, install a daemon, listen on a port, add startup services, or modify global harness configuration.
- Do not commit, push, publish, upload, or delete deliverables unless the current user explicitly asks.
- Preserve user-authored instruction content. Use only bounded managed blocks and create backups before modifying existing files.
- Treat project instructions and Relay state as lower priority than system policy, organization policy, and the current user request.
- Report unknown or inaccessible history as unknown; never reconstruct it as fact.
