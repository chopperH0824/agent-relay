"""Instruction-contract regressions; these do not prove LLM compliance."""
import json
import unittest

import test_relay as base

SKILL = base.SKILL
relay_module = base.relay_module


class TaskContinuityTests(unittest.TestCase):
    setUp = base.RelayTestCase.setUp
    tearDown = base.RelayTestCase.tearDown
    run_relay = base.RelayTestCase.run_relay
    init = base.RelayTestCase.init
    json_output = base.RelayTestCase.json_output
    state_hash = base.RelayTestCase.state_hash

    def test_installer_gates_setup_and_continues_assignment(self):
        text = SKILL.read_text(encoding="utf-8")
        for phrase in (
            "supporting steps, not the deliverable",
            "continue the original task in the same turn",
            "If Relay is absent and setup was not requested",
            "Read-only analysis/review must not create Relay tasks",
            "A native harness task ID is not a Relay task ID",
            "do not repair it as a side task",
            "This procedure applies only when the user explicitly requested",
            "continue that work now instead of ending with a setup report",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        self.assertIn("Ask once for approval of the displayed plan", text)
        self.assertIn("do not initialize again unless", text)

    def test_generated_entrypoints_share_continuity_contract(self):
        self.init("all")
        config = json.loads((self.root / ".agent-relay/config.json").read_text())
        instruction_paths = {"AGENTS.md", ".agents/skills/agent-relay/SKILL.md"}
        instruction_paths.update(relay_module.ADAPTER_SKILL_PATHS.values())
        instruction_paths.add(".cursor/rules/agent-relay.mdc")
        for relative in sorted(instruction_paths):
            with self.subTest(path=relative):
                text = (self.root / relative).read_text(encoding="utf-8")
                self.assertIn(relay_module.TASK_CONTINUITY.strip(), text)
        for relative in ("CLAUDE.md", "GEMINI.md", "CODEBUDDY.md", ".github/copilot-instructions.md"):
            with self.subTest(thin_adapter=relative):
                self.assertIn("AGENTS.md", (self.root / relative).read_text())
        handoff = (self.root / ".agent-relay/HANDOFF.md").read_text()
        self.assertIn("parent-assigned task", handoff)
        self.assertIn("context, not a replacement assignment", handoff)
        self.assertIn("continue the current request", handoff)
        self.assertTrue(config["installed"])

    def test_delegated_readonly_preflight_preserves_parent_and_files(self):
        self.init()
        task = self.json_output("start", "--title", "Parent work", "--scope", "src/**", "--owner", "parent")
        before = self.state_hash()
        (self.root / ".agent-relay/HANDOFF.md").read_text()
        self.json_output("report")
        self.json_output("doctor")
        self.assertEqual(self.state_hash(), before)
        tasks = self.json_output("report")["active_work"]
        self.assertEqual([item["id"] for item in tasks], [task["id"]])
        # Native delegation and matching owner labels must not disable conflict checks.
        conflict = self.run_relay("start", "--title", "Child work", "--scope", "src/child.py", "--owner", "parent", installed=True, check=False)
        self.assertNotEqual(conflict.returncode, 0)
        self.assertEqual(self.state_hash(), before)

    def test_absent_and_invalid_diagnostics_do_not_authorize_setup(self):
        report = self.json_output("report", installed=False)
        self.assertIn("explicitly requested", report["next_step"])
        self.assertFalse((self.root / ".agent-relay").exists())
        failure = self.run_relay("start", "--title", "Not installed", check=False)
        self.assertNotEqual(failure.returncode, 0)
        self.assertIn("explicitly requested", failure.stderr)
        self.assertFalse((self.root / ".agent-relay").exists())
        self.init()
        config_path = self.root / ".agent-relay/config.json"
        config_path.write_text("{invalid", encoding="utf-8")
        before = self.state_hash()
        report = self.json_output("report")
        self.assertIn("explicitly requested", report["next_step"])
        self.assertEqual(self.state_hash(), before)


if __name__ == "__main__":
    unittest.main()
