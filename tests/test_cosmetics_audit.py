import json
import unittest
from importlib import import_module

audit = import_module("research.cosmetics-ko.audit")


class CosmeticsPilot(unittest.TestCase):
    def test_sample(self):
        prompts = audit.read("prompts.json")
        rows = audit.read("observations.json")
        self.assertEqual(len(prompts), 8)
        self.assertFalse(any(audit.signals(p) for p in prompts.values()))
        self.assertEqual({(r["prompt_id"], r["replicate"]) for r in rows},
                         {(p, i) for p in prompts for i in (1, 2)})
        self.assertTrue(all(r["prior_recorded_tool_events"] == 0 for r in rows))
        self.assertEqual(audit.count(rows), dict(
            completed_runs=16, search_actions=83, queries=123, runs_with_search=16,
            first_batch_with_signal=16, first_string_with_signal=12,
            first_batch_with_brand_site=8, strings_in_first_batches=50,
            strings_with_signal=42))

    def test_marketplace_and_academy(self):
        self.assertFalse(audit.signals("site:oliveyoung.co.kr site:aad.org 로션"))
        self.assertTrue(audit.signals("site:ANUA.KR"))

    def test_action_order(self):
        def event(**action):
            return json.dumps({"type": "item.completed",
                               "item": {"type": "web_search", "action": action}})
        lines = [event(type="search", queries=["generic", "에뛰드"]),
                 event(type="open_page"), event(type="search", query="detail")]
        with self.assertRaises(ValueError):
            audit.extract(lines)
        row = audit.extract(lines + ['{"type":"turn.completed"}'])
        self.assertEqual(row["first_batch"], ["generic", "에뛰드"])
        self.assertEqual((row["search_actions"], row["query_count"]), (2, 3))
        self.assertEqual(audit.count([row])["first_string_with_signal"], 0)
