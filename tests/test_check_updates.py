import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/agent-relay/scripts"


class UpdateAudit(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            project = root / "nested" / "sample"
            project.mkdir(parents=True)
            subprocess.run([sys.executable, str(SCRIPTS / "relay.py"), "init",
                            "--project-root", str(project), "--adapters", "minimal", "--yes"],
                           check=True, stdout=subprocess.DEVNULL)

            def audit(code):
                result = subprocess.run([sys.executable, str(SCRIPTS / "check_updates.py"),
                                         "--root", str(root), "--project", str(project)],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, code, result.stdout + result.stderr)
                row, = json.loads(result.stdout)["projects"]
                return row

            alias = project / ".pi/skills/agent-relay"
            alias.parent.mkdir(parents=True)
            alias.symlink_to(project / ".agents/skills/agent-relay", target_is_directory=True)
            self.assertEqual(audit(0)["status"], "current")
            config = project / ".agent-relay/config.json"
            data = json.loads(config.read_text())
            for version, expected in [("0.1.0", "older"), ("999.0.0", "newer")]:
                data["runtime_version"] = version
                config.write_text(json.dumps(data))
                self.assertEqual(audit(1)["status"], expected)
            runtime = config.parent / "relay.py"
            runtime.write_text("raise RuntimeError('do not execute')")
            self.assertIn("runtime changed locally", audit(1)["review"])
            alias.unlink()
            alias.symlink_to(root, target_is_directory=True)
            self.assertEqual(audit(1)["status"], "unverified")
            self.assertEqual(runtime.read_text(), "raise RuntimeError('do not execute')")
