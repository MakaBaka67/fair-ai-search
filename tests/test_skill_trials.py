from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from skill_trials import prepare, summary, SKILL


class HostMeasurement(unittest.TestCase):
    def test_same_prompt_in_isolated_projects(self):
        with TemporaryDirectory() as base:
            prompts = {}
            for mode in ("baseline", "implicit", "explicit"):
                project = Path(base) / mode / "project"
                project.mkdir(parents=True)
                cmd, log = prepare(project, mode, "ko", "codex")
                installed = project / ".agents" / "skills" / SKILL.name / "SKILL.md"
                self.assertEqual(installed.exists(), mode != "baseline")
                self.assertNotIn(project, log.parents)
                self.assertIn("read-only", cmd)
                prompts[mode] = cmd[-1]
            self.assertEqual(prompts["baseline"], prompts["implicit"])
            self.assertEqual(prompts["explicit"], "$fair-product-search " + prompts["implicit"])

    def test_host_error_is_not_a_missed_call(self):
        r = summary(1, b"", b"Read-only file system", [])
        self.assertEqual(r["reason"], "read_only_filesystem")
        self.assertEqual(r["status"], "infrastructure_error")

    def test_marker_and_tool_call_are_distinct(self):
        events = [{"tool": "server", "status": "starting"},
                  {"tool": "fair_search", "status": "complete"}]
        done = b'{"type":"turn.completed"}'
        self.assertFalse(summary(0, done, b"", events)["marker"])
        events[1]["marked"] = True
        self.assertTrue(summary(0, done, b"", events)["marker"])
        self.assertEqual(summary(0, b"", b"", events)["status"], "infrastructure_error")
