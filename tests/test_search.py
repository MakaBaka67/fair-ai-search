import json
import shutil
import tempfile
import unittest
from pathlib import Path
from fair import read, search


class SearchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name) / "examples"
        shutil.copytree("examples", folder)
        self.policy = folder / "policy.json"
        self.alt = folder / "alternatives.json"

    def change(self, path, **updates):
        obj = read(path)
        (obj if isinstance(obj, dict) else obj[0]).update(updates)
        path.write_text(json.dumps(obj), encoding="utf-8")

    def test_choices(self):
        result = search(self.policy)
        self.assertEqual([r["id"] for r in result["ranked"]], ["Demo D", "Demo A"])
        self.assertEqual({r["id"] for r in result["excluded"]}, {"Demo B", "Demo C"})
        self.assertEqual(len(result["steps"]), 2)

    def test_source_order_changes_steps_but_not_ranking(self):
        sources = read(self.policy)["sources"]
        before = search(self.policy)
        self.change(self.policy, sources=sources[::-1])
        after = search(self.policy)

        self.assertEqual(
            [(r["id"], r["score"]) for r in before["ranked"]],
            [(r["id"], r["score"]) for r in after["ranked"]],
        )
        self.assertEqual(
            {r["id"] for r in before["excluded"]},
            {r["id"] for r in after["excluded"]},
        )
        self.assertEqual([s["source"] for s in before["steps"]], sources)
        self.assertEqual([s["source"] for s in after["steps"]], sources[::-1])

    def test_user_controls_weights(self):
        self.change(self.policy, priorities={"long-cable": 4})
        self.assertEqual(search(self.policy)["ranked"][0]["id"], "Demo A")

    def test_sales_do_not_change_rank(self):
        before = search(self.policy)
        self.change(self.alt, sales=10000000, brand="Example")
        self.assertEqual(before, search(self.policy))

    def test_unavailable_source_blocks_partial_ranking(self):
        self.alt.unlink()
        result = search(self.policy)
        self.assertEqual((result["status"], result["ranked"]), ("blocked", []))

    def test_unknown_disclosure(self):
        self.change(self.alt, sponsored=None)
        self.assertEqual(len(search(self.policy)["ranked"]), 1)

    def test_conflict(self):
        self.change(self.alt, id="Demo A")
        self.assertEqual(search(self.policy)["ranked"], [])

    def test_duplicate_evidence_preserves_score(self):
        before = search(self.policy)
        original = next(row for row in before["ranked"] if row["id"] == "Demo A")
        duplicate = dict(read(self.policy.parent / "catalog.json")[0], evidence="fixture A alternate")
        self.alt.write_text(json.dumps(read(self.alt) + [duplicate]), encoding="utf-8")

        result = search(self.policy)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(
            [(row["id"], row["score"]) for row in result["ranked"]],
            [(row["id"], row["score"]) for row in before["ranked"]],
        )
        candidate = next(row for row in result["ranked"] if row["id"] == "Demo A")
        self.assertEqual(candidate["points"], original["points"])
        self.assertCountEqual(candidate["records"], [
            {"id": "Demo A", "source": "catalog.json", "evidence": "fixture A"},
            {"id": "Demo A", "source": "alternatives.json", "evidence": "fixture A alternate"},
        ])

    def test_conflicting_duplicate_evidence_excludes_only_that_candidate(self):
        duplicate = dict(read(self.policy.parent / "catalog.json")[0],
                         evidence="fixture A alternate")
        duplicate["features"] = duplicate["features"] + ["wide-coverage"]
        self.alt.write_text(json.dumps(read(self.alt) + [duplicate]), encoding="utf-8")

        result = search(self.policy)
        self.assertEqual(result["status"], "complete")
        self.assertEqual([row["id"] for row in result["ranked"]], ["Demo D"])
        conflicts = [row for row in result["excluded"] if row["id"] == "Demo A"]
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0]["reason"], "conflicting features")
        self.assertCountEqual(conflicts[0]["records"], [
            {"id": "Demo A", "source": "catalog.json", "evidence": "fixture A"},
            {"id": "Demo A", "source": "alternatives.json", "evidence": "fixture A alternate"},
        ])

    def test_invalid_weight(self):
        self.change(self.policy, priorities={"long-cable": -1})
        self.assertEqual(search(self.policy)["status"], "blocked")

    def test_no_match(self):
        self.assertEqual(search(self.policy, ["speaker"])["ranked"], [])
