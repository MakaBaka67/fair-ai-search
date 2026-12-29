from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from skill_trials import prepare, summary, SKILL


class HostMeasurement(unittest.TestCase):
    def test_same_prompt_in_isolated_projects(self):
        with TemporaryDirectory() as base:
            prompts = {}
            for mode in ("baseline", "implicit", "explicit", "natural"):
                project = Path(base) / mode / "project"
                project.mkdir(parents=True)
                cmd, log = prepare(project, mode, "ko", "codex")
                installed = project / ".agents" / "skills" / SKILL.name / "SKILL.md"
                self.assertEqual(installed.exists(), mode != "baseline")
                self.assertNotIn(project, log.parents)
                self.assertIn("read-only", cmd)
                prompts[mode] = cmd[-1]
            for hint in ("FAIR", "fair_search", "카탈로그", "스킬"):
                self.assertNotIn(hint, prompts["natural"])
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

    def test_cancelled_approval_is_an_attempt(self):
        events = [{"tool": "server", "status": "starting"}]
        lines = (b'{"item":{"type":"mcp_tool_call","tool":"fair_search","status":"failed",'
                 b'"error":{"message":"MCP tool call cancelled: interactive approval is unavailable in exec mode"}}}\n'
                 b'{"type":"turn.completed"}')
        self.assertEqual(summary(0, lines, b"", events)["status"], "approval_unavailable")
