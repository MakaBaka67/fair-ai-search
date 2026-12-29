import json
import os
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from benchmark import classify
from discovery import discover

PAIR = ["brave", "tavily"]
LINK = {"title": "Fixture", "url": "https://example.org/a"}


def fake(req):
    if req.data:
        return {"results": [dict(LINK, url=LINK["url"] + "#details")]}
    return {"web": {"results": [LINK]}}


@patch.dict(os.environ, {"BRAVE_SEARCH_API_KEY": "dummy-b", "TAVILY_API_KEY": "dummy-t"})
class DiscoveryTests(unittest.TestCase):
    def test_merge_without_rank(self):
        result = discover("q", PAIR, transport=fake)
        self.assertEqual(result["ranked"], [])
        self.assertEqual(len(result["leads"]), 1)
        self.assertEqual(set(result["leads"][0]["sources"]), set(PAIR))
        self.assertNotIn("dummy", str(result))

    def test_reordered_sources(self):
        self.assertEqual(discover("q", PAIR, transport=fake)["leads"],
                         discover("q", PAIR[::-1], transport=fake)["leads"])

    def test_paid_marker(self):
        def marked(req):
            return {"results": [dict(LINK, sponsored=True)]} if req.data else fake(req)
        result = discover("q", PAIR, transport=marked)
        self.assertEqual(result["status"], "discovery_only")
        self.assertEqual(result["leads"], [])

    def test_failed_provider(self):
        def failed(req):
            if req.data:
                raise HTTPError(req.full_url, 429, "slow down", {}, None)
            return fake(req)
        r = discover("q", PAIR, transport=failed)
        self.assertEqual((r["status"], r["leads"], r["steps"][1]["error"]), ("blocked", [], "HTTP 429"))

    def test_unusable(self):
        for bad in [{}, {"results": [{"title": "x", "url": "file:///tmp/a"}]}, {"error": "x"}]:
            r = discover("q", PAIR, transport=lambda req: bad if req.data else fake(req))
            self.assertEqual(r["status"], "blocked")

    def test_invalid_sources_and_language(self):
        for sources, lang in [(["brave"], "en"), (["brave"]*2, "en"), (PAIR, "a.b")]:
            self.assertEqual(discover("q", sources, lang, fake)["steps"], [])

    def test_no_keys(self):
        with patch.dict(os.environ, {}, clear=True):
            r = discover("q", PAIR, transport=self.fail)
            self.assertEqual(r["status"], "blocked")

    def test_public_sources(self):
        def fixture(req):
            parsed = urlsplit(req.full_url)
            fields = parse_qs(parsed.query)
            self.assertIn(["마이크"], fields.values())
            if parsed.hostname == "ko.wikipedia.org":
                return {"query": {"search": [{"pageid": 123, "title": "마이크"}]}}
            if parsed.hostname == "www.wikidata.org":
                return {"search": [{"id": "Q123", "label": "마이크"}]}
            return {"message": {"items": [{"DOI": "x", "URL": "https://doi.org/x", "title": ["T"]}]}}
        r = discover("마이크", lang="ko", transport=fixture)
        self.assertEqual(len(r["leads"]), 3)
        self.assertEqual(r["ranked"], [])

    def test_unicode_and_keys(self):
        def fixture(req):
            self.assertNotIn("dummy", req.full_url)
            if req.data:
                self.assertEqual(json.loads(req.data)["query"], "마이크 & mic")
                self.assertEqual(req.get_header("Authorization"), "Bearer dummy-t")
            else:
                self.assertEqual(parse_qs(urlsplit(req.full_url).query)["q"], ["마이크 & mic"])
                self.assertEqual(req.get_header("X-subscription-token"), "dummy-b")
            return fake(req)
        self.assertEqual(discover("마이크 & mic", PAIR, "ko", fixture)["status"], "discovery_only")


class BenchmarkTests(unittest.TestCase):
    def test_classification(self):
        events = [{"tool": "server", "status": "starting"}]
        self.assertEqual(classify(0, []), "infrastructure_error")
        self.assertEqual(classify(1, events), "infrastructure_error")
        self.assertEqual(classify(0, events), "no_observed_call")
        events.append({"tool": "fair_search", "status": "complete"})
        self.assertEqual(classify(0, events), "called")
        events.append({"tool": "fair_search", "status": "blocked"})
        self.assertEqual(classify(0, events), "blocked")
