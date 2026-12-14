# Agent Relay Protocol Reference

## Lifecycle

1. `init --dry-run` computes the complete installation plan without writing.
2. `init --yes` creates canonical state, installs the project runtime, verifies a recovery path for modified files, and writes bounded adapters.
3. `start` captures a sanitized environment snapshot, creates a task lease, and rejects overlapping active write scopes.
4. `checkpoint` records a concise event, updates the task, and renews its lease.
5. `finish` records the result and verification, changes task status, releases the lease, and refreshes `HANDOFF.md`.
6. `report` and `recall` read state without side effects.
7. On an explicit request to preserve a version, `seal` creates a new non-overwriting `vNNN` directory and SHA-256 manifest.

The current user request always outranks goals and historical next steps.

## Project state

```text
.agent-relay/
├── HANDOFF.md
├── relay.py
├── config.json
├── goals.json
├── tasks/
├── events/
├── versions/
├── environments/
│   ├── shared/
│   └── local/
├── integrations/
├── backups/
└── runtime/
```

The current runtime retains project schema `2` and report schema `1`. Schema `1` projects from 0.1.x can be read by the new installer. Project writes with the new code require an approved migration or refresh. State files are written using temporary files and atomic rename.

- `config.json`: runtime/schema version, installed runtime SHA-256, project UUID, adapter inventory, managed path metadata, current environment ID, safety policy, `hooks`, `coordination`, and the migration log.
- `goals.json`: explicit or candidate goals with long-term/short-term scope and lifecycle status.
- `tasks/<id>.json`: owner, status, lease expiration, write scopes, result, changed paths, verification, blockers, and next step.
- `events/<id>.json`: one immutable operational event per file.
- `versions/vNNN/manifest.json`: label, summary, Git state, selected artifacts, byte sizes, SHA-256 values, and source event IDs.
- `environments/shared/<id>.json`: sanitized OS, architecture, Python, Git, harness, model, and capability names.
- `environments/local/current.json`: machine paths; ignored by Git.

## Command contracts

| Command | State effect | Key behavior |
| --- | --- | --- |
| `init` | Write | Requires `--yes`; use `--dry-run` first |
| `migrate` | Write | Requires `--yes`; previews schema `1` to `2` upgrade and backs up state |
| `hooks` | Write/read | `status`, `enable`, `disable`; project-local opt-in only |
| `hook` | Write/read | Bounded JSON on stdin for `before-write`, `checkpoint`, `task-finish`; `session-start`/`session-end` are read only |
| `worktree` | Write/read | `status`, `enable`, `disable`; shared leases in the common Git directory |
| `recall` | Read only | Search a single project's history and return cited results |
| `decision` | Write/read | Add an immutable decision event or list current and historical choices |
| `takeover` | Write | Explicit, audited transfer of one live task |
| `start` | Write | Claims project-relative write scopes and creates a lease |
| `checkpoint` | Write | Updates one active task and renews its lease |
| `finish` | Write | Completes, blocks, or cancels one task and releases its lease |
| `goal` | Write/read | Adds, lists, pauses, completes, or supersedes goals |
| `report` | Read only | Fixed concise, expanded, or JSON status |
| `status` | Read only | Goals, tasks, the latest ten events, versions and adapter metadata |
| `doctor` | Read only | Validates state, managed adapters, checksums, and token patterns |
| `seal` | Write | Requires explicit scope and `--yes`; never overwrites a version |
| `uninstall` | Write | Removes managed capability while preserving history |
| `purge` | Destructive | Requires `--yes --confirm <project-name>` |

`report --json` is the stable integration surface for hooks, scripts, MCP tools, and nonstandard harness bridges. Its v1 contract is bundled at [`assets/report.schema.json`](../assets/report.schema.json).

### Search and decisions

`recall [terms ...] [--topic term] [--scope path-or-glob] [--since YYYY-MM-DD] [--until YYYY-MM-DD] [--kind all|task|decision|goal] [--history] [--limit 5] [--json]` searches one project. The shared installer accepts `--project-root` for older installations. It reads local data without executing any project runtime, following evidence paths, building a persistent index or scanning conversations. Separate terms are required together. A quoted `"dial|knob"` matches either name. Matching normalizes Unicode, case and whitespace. Date bounds include both local calendar days. A result limit from 1 to 20 and up to 16 terms of 256 characters each are supported.

Results carry `kind`, `status`, `id`, `matched_at`, excerpts, source relative to `.agent-relay/` and up to five evidence paths and scopes. `total` counts unique matches before limiting. `skipped` counts missing timestamps and orphaned progress events. The latest task and all of its checkpoints compete for one result. Checkpoint matches carry the event date and the task's current recorded status. Confirmed decisions and explicit goals receive priority. Direct summary/context hits, time and a deterministic source tie-breaker order similar matches. Treat stored evidence as leads that can age. The history flag includes cancelled and expired tasks, inactive goals and replaced decisions.

`decision add "choice" --reason "why"` records a proposal unless `--basis confirmed` is supplied for an explicit decision. Optional repeated `--topic`, `--scope` and `--evidence` associate names, intended paths and existing project files. Evidence paths cannot contain symlinks or reference Git or Relay internals. Only the path is recorded. Link a live owned task with `--task-id` and, where required, `--owner`. A confirmed replacement uses `--supersedes <current-event-id>`. Unspecified topics and scopes carry forward. Evidence does not. The old event remains byte-for-byte intact. `decision list --history` exposes both directions of the chain. A proposal cannot replace a current record.

### Ownership and task continuity

A new task uses a digest of the first nonempty session identifier in `AGENT_RELAY_SESSION_ID`, `CODEX_THREAD_ID`, `CLAUDE_SESSION_ID`, `OMP_SESSION_ID`, `PI_SESSION_ID` or `OPENCODE_SESSION_ID`. Set the override to an opaque stable identifier for a wrapper. The raw value is never needed in the command line. `checkpoint` and `finish` require the explicit task ID. A bound task rejects missing or different session evidence. If the original runner had no stable ID and supplied an owner label, repeat that label with `--owner`. For pre-existing unbound tasks and anonymous runners without a label, the task ID is the only available check. Prefer a distinct owner or session ID for every conversation.

`--changed` entries must be covered by a declared scope. A literal directory covers its descendants, `*` matches within one component and `**` matches zero or more components. This validates records and cannot prevent a separate editor from writing files. Separate active tasks keep their own next steps. An expired task cannot select a next step or accept an update.

For a coordinated live transfer, use `takeover --task-id ID --from-owner A --owner B --reason "handoff" --yes`. The event captures the reason and owner change, with no scope expansion or lease extension. An expired lease requires a replacement task. On completed or cancelled work, explicitly restate any remaining caveats and next action. Old checkpoint blockers remain available in event history.

### Status semantics

- `project_goal` selects the most recently updated active explicit long-term goal, breaking ties by insertion order. Short-term goals and candidates remain visible in `goals`. `current_decisions` lists up to three recent confirmed choices.
- `last_completed` includes only `task-finished` events with `status=completed`. Missing status is unknown, not inferred as completion.
- `blocked_work` lists tasks whose recorded status is blocked; `last_blocked` is historical context. A later unrelated completion does not resolve them.
- `completion_caveats` contains blockers recorded on the last completed event. These are carried-forward observations, not a live issue tracker.
- `doctor` warns on expired active leases and runtime ownership mismatches. Its `warning` result exits `0`; failures exit `1`. `report` uses `stale` for expired leases or an old handoff.
- Relay health does not establish product acceptance, deployment, approval, or external-service state.

### Drift coverage

`version_state.drift_basis` labels `unsealed_changes`: `git` counts porcelain working-tree entries, `artifact-manifest` counts changed/missing paths in the latest seal, and `unknown` has no comparison baseline. Git cleanliness is not a comparison against the sealed Git commit.

`artifact_drift` is available for Git and non-Git projects when the latest seal has selected artifacts. It lists `changed`, `missing`, `unsafe`, and `unknown` paths; `status=complete` means the comparison finished, not that files are unchanged. Reads are limited to 100 MiB and 10,000 manifest entries per report. Unreadable, oversized, non-regular, symlink, or unsafe paths are never silently reported unchanged. For a non-Git incomplete comparison, `unsealed_changes` is `"unknown"`.

Only the latest manifest's files are compared; newly added or unselected files are outside coverage. Sealed-copy integrity remains the separate `doctor` check.

### Schema migration

Use `migrate --dry-run` on the new installer for schema 1. Approval with `--yes` refreshes the runtime and managed entries, updates the config and goals schema markers, sets hooks off and coordination local, refreshes the local environment and handoff, and appends a migration event. Existing goal entries, task files, prior events, sealed copies and shared environment history are preserved. Schema 2 migration is a no-op. Use `init` to refresh a schema 2 runtime. Future schemas are refused.

### Lifecycle hooks

Hooks are off by default. With hooks enabled, `hook session-start --topic term` accepts repeated topic arguments and returns read-only `recall` alongside `report`. Without topics its response is unchanged. `hooks enable` edits only `config.json`, `HANDOFF.md`, events, and backups; it never writes harness configuration. Disabled hooks return `{"enabled": false, "ignored": true}` without writing. Enabled hook payloads are capped at 64 KiB, must be JSON objects, and accept only documented fields:

| Event | Required | Optional |
| --- | --- | --- |
| `before-write` | `title` | `owner`, `scopes`, `harness`, `model`, `capabilities`, `lease_minutes`, `goal` |
| `checkpoint` | `task_id`, `summary` | `owner`, `changed`, `verification`, `blockers`, `next_step`, `lease_minutes` |
| `task-finish` | `task_id`, `result`, `status` | `owner`, `changed`, `verification`, `blockers`, `next_step` |

`task-finish` status must be `completed`, `blocked`, or `cancelled`. String fields are non-empty and at most 4,096 characters; list fields hold at most 128 non-empty strings. Invalid input fails before any write.

### Cross-worktree coordination

Each worktree opts in separately with `worktree enable --yes`. The shared registry is `<common git dir>/agent-relay/coordination.json` with a sibling `coordination.lock`, so Git worktree cleanup cannot discard claims. A claim records the worktree ID (a hash of the worktree root), owner, write scopes, and lease expiry. `start` rejects overlapping scopes held by another worktree, and `finish`/`checkpoint` require the local claim to match the shared one. `doctor` fails if an active local task has a missing or inconsistent shared claim. `worktree disable` is refused while this worktree holds active claims, and `uninstall` runs it first. Coverage is same-machine worktrees that share one common Git directory; a worktree without its own Relay installation stays local.

### Upgrades and fleet audits

Run the new installer against an explicitly selected existing project using its existing adapter mode. Preview and confirm `init` as usual. The runtime must match its recorded SHA-256 or one of the known pre-checksum v0.1.0 revisions. Unknown local edits cause a conflict; no force-replace flag is provided.

A refresh records a `rollback` plan with the files that would be replaced and either a verified Git reference or one private rolling recovery directory. No-op refreshes do not append events or rewrite files. Edited owned bridges are retained, and a schema 1 refresh performs the same migration as `migrate --yes`. See [operations](OPERATIONS.md) for the recovery boundary.

`scripts/fleet_report.py` reads approved `--project` paths and/or each `--root` plus immediate children using the trusted installer code. It never executes project-local Python, initializes projects, or writes results. Missing explicit projects and invalid state remain visible. `runtime_version` comes from installed metadata; doctor results use the current reader. The scan is sequential and a full doctor may read all sealed copies. Exit `0` means the audit completed, not that every row is healthy.

## Report health

- `healthy`: canonical state and required entry points are present; no expired active lease was found.
- `stale`: state is readable, but a lease expired or `HANDOFF.md` trails the latest event.
- `degraded`: required state, adapters, or environment references are missing or invalid.
- `uninitialized`: no valid `config.json` exists.

## Concurrency

Each modifying command acquires `.agent-relay/runtime/state.lock` with exclusive creation, and coordinated worktrees additionally take the shared `<common git dir>/agent-relay/coordination.lock`. A lock older than two minutes is reclaimed only when its recorded PID is gone; a live owner keeps the lock. Locks record an identity and are removed only by their owner. Task leases remain independent.

Write-scope comparisons are deliberately conservative. Exact paths, matching globs, and overlapping literal prefixes conflict. Pure reading needs no lifecycle command or lease. Network filesystems, cloud-sync folders, and cross-machine locking are outside the consistency guarantee, and worktree coordination does not extend it.

## Version sealing

Artifact paths must remain inside the project and outside `.agent-relay/`. Symlinks are rejected. The default artifact limit is 100 MiB and may be raised explicitly with `--max-bytes`.

Copied artifacts are stored under `versions/vNNN/artifacts/` and ignored by Git by default; manifests remain shareable. A Git code project may create a manifest-only seal that records `HEAD` and dirty state without creating a commit.

## Exit behavior

- `0`: command completed; `report` may still describe stale or degraded state.
- `1`: invalid state, conflict, failed confirmation, doctor failure, unsafe path, or other user-actionable error.
- `2`: argparse usage error.
- `130`: interrupted by the user.
