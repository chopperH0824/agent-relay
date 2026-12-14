"""Behavioral regressions for local memory, ownership and release upgrades."""
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

import test_relay as base


class RelayV03(unittest.TestCase):
    setUp = base.RelayTestCase.setUp
    tearDown = base.RelayTestCase.tearDown
    run_relay = base.RelayTestCase.run_relay
    init = base.RelayTestCase.init
    json_output = base.RelayTestCase.json_output
    state_hash = base.RelayTestCase.state_hash

    def session(self, name, *args, check=True):
        return self.run_relay(*args, "--json", installed=True, check=check,
                              env={"AGENT_RELAY_SESSION_ID": name})

    def test_explicit_id_and_session_required_even_with_one_live_task(self):
        self.init()
        a = "synthetic-session-a"
        b = "synthetic-session-b"
        task = json.loads(self.session(a, "start", "--title", "First",
                                       "--owner", "device", "--scope", "src/**").stdout)
        before = self.state_hash()
        for op, flag in (("finish", "--result"), ("checkpoint", "--summary")):
            missing = self.session(a, op, flag, "wrong", check=False)
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("--task-id", missing.stderr)
            wrong = self.session(b, op, flag, "wrong", "--task-id", task["id"],
                                 "--owner", "device", check=False)
            self.assertIn("another session", wrong.stderr)
        wrong = self.session(a, "finish", "--result", "wrong", "--task-id", task["id"],
                             "--changed", "src-elsewhere/a.py", check=False)
        self.assertIn("outside", wrong.stderr)
        self.assertEqual(before, self.state_hash())
        self.assertNotIn(a, "".join(p.read_text() for p in
                                     (self.root / ".agent-relay").rglob("*.json")))
        self.session(a, "finish", "--task-id", task["id"], "--result", "done",
                     "--changed", "src/ui/main.py")

    def test_transfer_audits_owner_and_preserves_lease(self):
        self.init()
        task = json.loads(self.session("first", "start", "--title", "Document",
                                       "--owner", "writer", "--scope", "docs/**/*.md").stdout)
        call = ("takeover", "--task-id", task["id"], "--from-owner", "writer",
                "--owner", "reviewer", "--reason", "Approved handoff")
        before = self.state_hash()
        self.assertNotEqual(self.session("second", *call, check=False).returncode, 0)
        self.assertEqual(before, self.state_hash())
        result = json.loads(self.session("second", *call, "--yes").stdout)
        self.assertEqual(task["lease_expires_at"], result["task"]["lease_expires_at"])
        self.assertEqual(task["write_scopes"], result["task"]["write_scopes"])
        finish = ("finish", "--task-id", task["id"], "--result", "done",
                  "--changed", "docs/guide.md")
        self.assertIn("another session", self.session("first", *finish, check=False).stderr)
        self.session("second", *finish)
        event = next(e for e in self.json_output("status")["recent_events"]
                     if e["type"] == "task-transferred")
        self.assertEqual(event["previous_owner"], "writer")
        self.assertEqual(event["owner"], "reviewer")

    def test_labeled_task_without_session_requires_matching_owner(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.init()
            task = self.json_output("start", "--title", "Draft", "--owner", "desk")
            args = ("finish", "--task-id", task["id"], "--result", "done")
            before = self.state_hash()
            for extra in ((), ("--owner", "other")):
                self.assertNotEqual(self.run_relay(*args, *extra, installed=True,
                                                   check=False).returncode, 0)
            self.assertEqual(before, self.state_hash())
            self.json_output(*args, "--owner", "desk")

    def test_short_goal_and_previous_checkpoint_do_not_take_over(self):
        self.init()
        self.json_output("goal", "add", "Durable purpose", "--kind", "explicit")
        a = self.json_output("start", "--title", "Z first", "--goal", "Write copy today")
        self.json_output("checkpoint", "--task-id", a["id"], "--summary", "first draft",
                         "--blocker", "Awaiting review", "--next-step", "Check first")
        b = self.json_output("start", "--title", "A second")
        self.json_output("checkpoint", "--task-id", b["id"], "--summary", "second draft",
                         "--next-step", "Check second")
        report = self.json_output("report")
        self.assertIn("Multiple", report["next_step"])
        handoff = (self.root / ".agent-relay/HANDOFF.md").read_text()
        for text in ("Check first", "Check second"):
            self.assertIn(text, handoff)
            self.assertIn(text, self.run_relay("report", installed=True).stdout)
        for task in (b, a):
            self.json_output("finish", "--task-id", task["id"], "--result", "Reviewed")
        report = self.json_output("report")
        self.assertEqual(report["project_goal"], "Durable purpose")
        self.assertNotIn("Check first", report["next_step"])
        self.assertEqual(report["completion_caveats"], [])
        self.assertEqual(len(report["goals"]), 2)

    def test_checkpoint_survives_unrelated_work_with_old_schema_and_no_side_effects(self):
        self.init()
        task = self.json_output("start", "--title", "D 42 面板", "--scope", "notes/**")
        self.json_output("checkpoint", "--task-id", task["id"], "--summary",
                         "确认交互间距以防止误触", "--changed", "notes/ui.md")
        self.json_output("finish", "--task-id", task["id"], "--result", "文案更新")
        for i in range(5):
            other = self.json_output("start", "--title", "Packaging %s" % i)
            self.json_output("finish", "--task-id", other["id"], "--result", "Proofread")
        self.assertNotIn("间距", json.dumps(self.json_output("status"), ensure_ascii=False))
        for v in (2, 1):
            for name in ("config.json", "goals.json"):
                p = self.root / ".agent-relay" / name
                data = json.loads(p.read_text())
                data["schema_version"] = v
                p.write_text(json.dumps(data))
            before = self.state_hash()
            data = self.json_output("recall", "Ｄ４２|D42Pro", "--topic", "交互", "--scope", "notes",
                                    installed=False)
            self.assertEqual(data["state_schema_version"], v)
            self.assertEqual(data["total"], 1)
            hit = data["results"][0]
            self.assertEqual(hit["id"], task["id"])
            self.assertEqual(hit["match"], "checkpoint")
            self.assertEqual(hit["status"], "completed")
            self.assertTrue((self.root / ".agent-relay" / hit["source"]).is_file())
            self.assertIn("防止误触", hit["summary"])
            self.assertEqual(hit["evidence"], ["notes/ui.md"])
            self.assertEqual(self.json_output("recall", "间距", "--scope", "other")["total"], 0)
            self.assertEqual(before, self.state_hash())

    def test_decisions_are_evidenced_and_replaced_without_rewriting_history(self):
        self.init()
        proof = self.root / "notes.txt"
        proof.write_text("Review summary")
        first = self.json_output("decision", "add", "Keep the dial", "--topic", "Panel",
                                 "--reason", "glove use", "--basis", "confirmed", "--evidence", proof.name)
        path = self.root / ".agent-relay/events" / (first["id"] + ".json")
        original = path.read_bytes()
        before = self.state_hash()
        fail = self.run_relay("decision", "add", "A guess", "--reason", "unclear",
                              "--supersedes", first["id"], installed=True, check=False)
        self.assertNotEqual(fail.returncode, 0)
        self.assertEqual(before, self.state_hash())
        self.json_output("decision", "add", "Panel option", "--reason", "Needs testing")
        current = self.json_output("decision", "add", "Use keys", "--basis", "confirmed",
                                   "--reason", "Review approved", "--supersedes", first["id"])
        self.assertEqual(original, path.read_bytes())
        self.assertEqual(current["topics"], ["Panel"])
        self.assertEqual(current["evidence"], [])
        before = self.state_hash()
        hits = self.json_output("recall", "panel")["results"]
        self.assertEqual([h["status"] for h in hits], ["confirmed", "proposed"])
        self.assertEqual(hits[0]["supersedes"], first["id"])
        self.assertEqual(self.json_output("recall", "glove")["total"], 0)
        old = self.json_output("recall", "glove", "--history")["results"][0]
        self.assertEqual((old["status"], old["superseded_by"]), ("superseded", current["id"]))
        self.assertEqual(old["evidence"], [proof.name])
        self.assertEqual(len(self.json_output("decision", "list", "--history")), 3)
        self.assertEqual(len(self.json_output("decision", "list")), 2)
        self.assertEqual(self.json_output("report")["current_decisions"][0]["id"], current["id"])
        handoff = (self.root / ".agent-relay/HANDOFF.md").read_text()
        self.assertIn("Use keys", handoff)
        self.assertNotIn("Keep the dial", handoff)
        self.assertNotIn("Panel option", handoff)
        self.assertEqual(before, self.state_hash())

    def test_recall_guards_paths_limits_and_untrusted_state(self):
        self.init()
        notes = self.root / "notes"
        notes.mkdir()
        (notes / "spec").write_text("ignored file body")
        (self.root / "alias").symlink_to(notes, target_is_directory=True)
        before = self.state_hash()
        for arg in ("../outside", "alias/spec", ".agent-relay/relay.py", "missing"):
            fail = self.run_relay("decision", "add", "Pick A", "--reason", "review",
                                  "--evidence", arg, installed=True, check=False)
            self.assertNotEqual(fail.returncode, 0)
        for args in (("--limit", "21"), ("--since", "bad"), ("--scope", "../outside"),
                     ("--since", "2025-12-25", "--until", "2025-11-01"), ("word|",)):
            self.assertNotEqual(self.run_relay("recall", *args, check=False).returncode, 0)
        self.assertEqual(before, self.state_hash())
        rogue = self.root / ".agent-relay/events/rogue.json"
        rogue.symlink_to(notes / "spec")
        fail = self.run_relay("recall", "anything", check=False)
        self.assertIn("symlink", fail.stderr)

    def test_local_dates_duplicate_hits_and_sensitive_fields(self):
        self.init()
        goal = self.json_output("goal", "add", "Panel", "--kind", "candidate")
        task = self.json_output("start", "--title", "Panel", "--scope", "app/**")
        self.json_output("checkpoint", "--task-id", task["id"], "--summary", "Panel review")
        self.json_output("finish", "--task-id", task["id"], "--result", "Panel complete")
        p = self.root / ".agent-relay/tasks" / (task["id"] + ".json")
        content = json.loads(p.read_text())
        content["updated_at"] = "2020-01-31T16:00:00Z"
        p.write_text(json.dumps(content))
        got = self.run_relay("recall", "Panel", "--since", "2020-02-01", "--until", "2020-02-01",
                             "--json", env={"TZ": "Asia/Shanghai"})
        self.assertEqual(json.loads(got.stdout)["results"][0]["id"], task["id"])
        self.assertEqual(self.json_output("recall", "Panel", "--kind", "task")["total"], 1)
        self.assertEqual(self.json_output("recall", "Panel", "--kind", "goal")["results"][0]["id"],
                         goal["id"])
        self.assertEqual(len(self.json_output("recall", "--limit", "1")["results"]), 1)
        self.json_output("decision", "add", "Panel", "--reason", "password=synthetic-do-not-keep")
        self.assertNotIn("synthetic-do-not-keep", self.run_relay("recall", "panel").stdout)

    def test_session_start_topic_is_opt_in_and_read_only(self):
        self.init()
        self.json_output("goal", "add", "Remember typography", "--kind", "explicit")
        self.assertNotIn("recall", self.json_output("hook", "session-start", "--topic", "typography"))
        self.json_output("hooks", "enable", "--yes")
        before = self.state_hash()
        got = self.json_output("hook", "session-start", "--topic", "typography")
        self.assertEqual(got["recall"]["total"], 1)
        self.assertNotIn("recall", self.json_output("hook", "session-start"))
        self.assertEqual(before, self.state_hash())

    def test_repeat_init_is_a_real_noop_and_goals_have_a_recovery_plan(self):
        self.init()
        before = self.state_hash()
        for flag in ("--dry-run", "--yes"):
            result = self.json_output("init", "--adapters", "minimal", flag)
            self.assertEqual(result["writes"], 0)
            self.assertEqual(result["rollback"]["files"], [])
            self.assertEqual(before, self.state_hash())
        original = (self.root / ".agent-relay/goals.json").read_bytes()
        plan = self.json_output("init", "--adapters", "minimal", "--goal", "Research", "--dry-run")
        self.assertIn(".agent-relay/goals.json", plan["rollback"]["files"])
        self.assertEqual(before, self.state_hash())
        self.json_output("init", "--adapters", "minimal", "--goal", "Research", "--yes")
        recovery = self.root / ".agent-relay/backups/previous"
        self.assertEqual((recovery / ".agent-relay/goals.json").read_bytes(), original)
        snapshot = self.state_hash()
        self.json_output("init", "--adapters", "minimal", "--goal", "Research", "--yes")
        self.assertEqual(snapshot, self.state_hash())

    def test_migration_preview_matches_modified_files_and_preserves_goal_bytes(self):
        self.init()
        state = self.root / ".agent-relay"
        for name in ("config.json", "goals.json"):
            path = state / name
            legacy = json.loads(path.read_text())
            legacy["schema_version"] = 1
            path.write_text(json.dumps(legacy))
        original = {path.relative_to(self.root).as_posix(): path.read_bytes()
                    for path in self.root.rglob("*") if path.is_file()}
        plan = self.json_output("migrate", "--dry-run")
        modified = {item["path"] for item in plan["operations"] if item["action"] == "modify"}
        self.assertIn(".agent-relay/goals.json", modified)
        self.assertEqual(set(plan["rollback"]["files"]), modified)
        self.json_output("migrate", "--yes")
        recovery = self.root / plan["rollback"]["path"]
        for name, content in original.items():
            if (self.root / name).read_bytes() != content:
                self.assertIn(name, modified)
            if name in modified:
                self.assertEqual((recovery / name).read_bytes(), content)

    def test_rolling_backup_keeps_legacy_and_refuses_user_edits(self):
        self.init()
        state = self.root / ".agent-relay"
        backups = state / "backups"
        old = backups / "legacy"
        old.mkdir()
        (old / "saved").write_text("Earlier user archive")
        for setting in ("enable", "disable", "enable"):
            previous = (state / "config.json").read_bytes()
            self.json_output("hooks", setting, "--yes")
            self.assertEqual((backups / "previous/.agent-relay/config.json").read_bytes(), previous)
            self.assertEqual({p.name for p in backups.iterdir()}, {"legacy", "previous"})
        (backups / "previous/user-note").write_text("Do not discard this file")
        before = self.state_hash()
        fail = self.run_relay("hooks", "disable", "--yes", installed=True, check=False)
        self.assertIn("Preserving", fail.stderr)
        self.assertEqual(before, self.state_hash())

    def test_failed_snapshot_does_not_replace_last_recovery_or_change_project(self):
        self.init()
        self.json_output("hooks", "enable", "--yes")
        before = self.state_hash()
        with mock.patch.object(base.relay_module.shutil, "copy2", side_effect=OSError("full")):
            with self.assertRaises(OSError):
                base.relay_module.Relay(self.root).configure_hooks(False, False, True)
        self.assertEqual(self.state_hash(), before)

    def test_git_recovery_requires_exact_working_bytes(self):
        def git(*args):
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)
        git("init", "-q")
        path = self.root / "AGENTS.md"
        path.write_text("Committed text\n")
        git("add", "AGENTS.md")
        git("-c", "user.name=Test", "-c", "user.email=relay@example.invalid",
            "commit", "-qm", "fixture")
        plan = self.json_output("init", "--dry-run", "--adapters", "minimal", installed=False)
        self.assertTrue(plan["rollback"]["git_head"])
        self.assertIsNone(plan["rollback"]["path"])
        path.write_text("Unsaved work\n")
        git("add", "AGENTS.md")
        plan = self.json_output("init", "--dry-run", "--adapters", "minimal", installed=False)
        self.assertIsNone(plan["rollback"]["git_head"])
        self.init()
        self.assertEqual((self.root / plan["rollback"]["path"] / "AGENTS.md").read_text(),
                         "Unsaved work\n")

    def test_malformed_record_and_mismatched_id_fail_without_a_partial_answer(self):
        self.init()
        file = self.root / ".agent-relay/tasks/task-sample.json"
        for data in ([], {"id": "task-other"}, {"id": "task-sample", "title": "Guide",
                      "status": "completed", "verification": [None]}):
            file.write_text(json.dumps(data))
            before = self.state_hash()
            result = self.run_relay("recall", "guide", installed=False, check=False)
            self.assertEqual(result.returncode, 1)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(before, self.state_hash())
            self.assertEqual(self.json_output("report")["health"], "degraded")

    def test_scope_globs_do_not_treat_sibling_files_as_owned(self):
        contains = base.relay_module.scope_contains
        for name in ("a.md", "manual/a.md", "manual/v1/a.md"):
            self.assertTrue(contains("**/*.md", name))
        self.assertFalse(contains("manual/*.md", "manual/v1/a.md"))
        self.assertFalse(contains("design", "designs/draft.md"))
        self.assertFalse(contains("docs/v1.md", "docs/v2.md"))
        self.assertTrue(contains("docs", "docs/v2.md"))

    def test_hook_cannot_complete_another_session_or_store_a_foreign_decision(self):
        self.init()
        self.json_output("hooks", "enable", "--yes")
        task = json.loads(self.session("left", "start", "--title", "Write guide").stdout)
        before = self.state_hash()
        payload = json.dumps({"task_id": task["id"], "result": "Wrong", "status": "completed"})
        result = subprocess.run([sys.executable, str(self.root / ".agent-relay/relay.py"),
                                 "hook", "task-finish"], input=payload, text=True, capture_output=True,
                                cwd=self.root, env={**os.environ, "AGENT_RELAY_SESSION_ID": "right"})
        self.assertIn("another session", result.stderr)
        wrong = self.session("right", "decision", "add", "Wrong", "--reason", "Other",
                             "--task-id", task["id"], check=False)
        self.assertIn("another session", wrong.stderr)
        self.assertEqual(before, self.state_hash())

    def test_installer_reader_never_runs_an_old_project_script_or_writes_a_cache(self):
        self.init()
        self.json_output("goal", "add", "Review controls", "--kind", "explicit")
        path = self.root / ".agent-relay/relay.py"
        path.write_text("raise RuntimeError('must not run project code')\n")
        before = self.state_hash()
        result = self.json_output("recall", "controls", installed=False)
        self.assertEqual(result["total"], 1)
        self.assertEqual(self.state_hash(), before)
        self.assertFalse((self.root / ".agent-relay/__pycache__").exists())
