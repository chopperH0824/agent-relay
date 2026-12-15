# Agent Relay operations

Use the trusted installer's `scripts/relay.py` for an explicit install or upgrade. Use the installed project runtime `.agent-relay/relay.py` for ordinary writes. Status checks, reading history and starting a new conversation do not authorize installation or repair.

## Setup or refresh

1. Prefer the approved Git root or use the confirmed project folder. Check existing project instructions, opt-outs, alternative handoff mechanisms and `.agent-relay/config.json`.
2. For a fresh project, preview `python3 scripts/relay.py init --project-root "/absolute/project" --adapters auto --dry-run` from this Skill. For an existing project, retain its adapter mode. Show the actual scope, skipped entries, potential conflicts, and available recovery location. Ask once for approval unless the same reviewed scope is authorized.
3. Apply the identical command with `--yes` in place of `--dry-run`. Verify `doctor` and `report` using the project's own runtime. Report what changed and continue the assigned work.
4. On schema 1, the new installer's `migrate --project-root "/absolute/project" --dry-run` previews the same upgrade using the previous adapter mode. Follow a reviewed preview with `--yes`. Use `init` for a runtime refresh on schema 2. Running both commands is unnecessary. Keep changes local to the requested roots. An edited runtime or a modified recovery snapshot must be examined before replacement.

The preview includes state, runtime, environment, adapter and event writes. Recovery uses the exact Git commit when all replaced files match it. Otherwise the installer verifies one private rolling snapshot under `.agent-relay/backups/previous/`. Its `.relay-backup.json` lists original file hashes. Retain earlier user archives and pre-0.3 timestamped snapshots. To recover a specific operation, compare the manifest or recorded commit with the change plan and restore just the affected paths after approval. A recovery snapshot covers replaced files. Newly created files, appended events and external worktree registry changes are outside its scope.

## Adapter modes

- `minimal` creates an `AGENTS.md` managed block, the universal `.agents/skills/agent-relay/` bridge and managed Git ignore entries.
- `auto` adds adapters detected in this project and is the default.
- `all` writes all direct adapters. Use only for explicit broad portability. WorkBuddy uses a separate manual bridge. See [harness support](HARNESSES.md) for the precise inventory.

The installer respects local edits to owned bridges and replaces only its bounded blocks. Never force-refresh unrecognized code, move a user's material into Relay, or install global services.

## Optional features

- For an explicitly requested integration, preview `hooks enable --dry-run`, review, then use `--yes`. A wrapper can call `hook session-start --topic "Panel" --topic "spacing"` for project status and a read-only shortlist. Other hook input must follow the [protocol](PROTOCOL.md). Do not modify a runner's configuration silently.
- For shared claims in Git worktrees, preview `worktree enable --dry-run` and explain the registry inside the common Git directory. Each worktree opts in separately. Check `worktree status` and finish local claims before disabling coordination.
- For an authorized change of session, use `takeover --task-id "<live-id>" --from-owner "writer" --owner "reviewer" --reason "Agreed handoff" --yes`. Confirm the current owner, retain the scope and lease, and do not reuse this command for expired or closed work.
- To check several approved projects, run `python3 scripts/fleet_report.py --project "/absolute/a" --project "/absolute/b" --json`. Repeatable `--root` covers a directory and immediate children only. This reader imports trusted Skill code and does not run project scripts. A health report is not approval or delivery evidence.

## Preserve a requested version

A normal save, delivery, review or acceptance does not request an extra copy. When the user explicitly requests a preserved version, preview `seal --artifact "dist/output.pdf" --dry-run`. Review paths and size, ask only if scope is unclear, then use `--yes` with the confirmed files. Seals never overwrite prior versions. A manifest-only Git seal points to HEAD. It cannot recover uncommitted changes.

## Uninstall and restore

1. For ordinary removal, run the installed project's `uninstall --dry-run`. Show exactly which managed entries and runtime files will be removed, and which edits and history will remain. Obtain approval before `uninstall --yes`. Report preserved files, including edited bridges.
2. A full return to a structure without Relay requires a separate destructive preview. Together with the uninstall plan, explicitly list the loss of goals, events, decisions, tasks, versions and backups. Obtain explicit confirmation of permanent deletion and the project name.
3. After authorization, run safe uninstall first. Only then use the trusted installer's `python3 scripts/relay.py purge --project-root "/absolute/project" --yes --confirm "project"`. Respect the active harness's installation record for any project-level Skill removal. Never remove a global Skill without explicit global authorization. Restoration does not revert business-file edits.

## Shared Skill update checklist

1. Establish the intended release or source commit and compare the installed shared Skill and client links. For a release, run the repository tests, verify the tag, CI and GitHub Release if publication was requested. Never push or publish on the strength of an update request alone.
2. From the trusted target Skill run `python3 scripts/check_updates.py` before the update. The local user-owned inventory at `~/.config/agent-relay/projects.json` is outside the Skill and repository. Example: `{"roots":["~/Projects"],"projects":["~/work/extra"]}`. Roots are recursive. Projects are exact paths. Explicit repeatable `--root` and `--project` replace the inventory. If absent, use approved project locations or request the missing scope. Never scan the home or filesystem root. Check approved harness indexes for additional project roots, including worktrees. Do not claim full coverage if paths were inaccessible.
3. Update the shared Skill in place within authorization and verify its contents and links. For each authorized older installation, retain adapter mode, review the installer preview, recovery path and conflicts, then apply and verify as above. Preserve local edits, incomplete copies and newer versions for review. Do not initialize missing projects. Full Skill copies may need a separate refresh. Review the diff and local ownership first.
4. Run the check again from the installed shared Skill. Report the target version, coverage, updated, current, skipped, unresolved and unreadable projects. Exit 0 means all discovered installations matched, 1 flags differences or unverified projects, 2 indicates incomplete discovery or invalid configuration. Compare installed runtime hashes, bridge templates and full Skill files. The check reads Relay metadata and software only, never project tasks or conversation content. It runs during agent-led updates, with no daemon or scheduled job.
