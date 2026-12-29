"""Opt-in source discovery. Nothing returned here is a verified product."""
import argparse
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit, urldefrag
from urllib.request import Request, HTTPRedirectHandler, build_opener

PUBLIC = ("wikipedia", "wikidata", "crossref")
KEYS = {"brave": "BRAVE_SEARCH_API_KEY", "tavily": "TAVILY_API_KEY"}
SUPPORTED = PUBLIC + tuple(KEYS)
MAX_BYTES = 2_000_000


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request_for(provider, query, lang):
    headers = {"User-Agent": "ProjectFAIR/0.2 (https://github.com/seogongteak-dotcom/fair-ai-search)",
               "Accept": "application/json"}
    if provider == "wikipedia":
        url = f"https://{lang}.wikipedia.org/w/api.php"
        args = dict(action="query", list="search", srsearch=query, format="json")
    elif provider == "wikidata":
        url = "https://www.wikidata.org/w/api.php"
        args = dict(action="wbsearchentities", search=query, language=lang, format="json")
    elif provider == "crossref":
        url = "https://api.crossref.org/works"
        args = dict(query=query, rows=5)
    elif provider == "brave":
        url = "https://api.search.brave.com/res/v1/web/search"
        headers["X-Subscription-Token"] = os.environ[KEYS[provider]]
        args = dict(q=query, count=5, search_lang=lang)
    elif provider == "tavily":
        headers.update({"Authorization": "Bearer " + os.environ[KEYS[provider]],
                        "Content-Type": "application/json"})
        body = json.dumps(dict(query=query, max_results=5, search_depth="basic")).encode()
        return Request("https://api.tavily.com/search", body, headers)
    else:
        raise ValueError("unknown provider")
    return Request(url + "?" + urlencode(args), headers=headers)


def fetch(request):
    with build_opener(NoRedirect()).open(request, timeout=20) as response:
        payload = response.read(MAX_BYTES + 1)
        if len(payload) > MAX_BYTES:
            raise ValueError("response too large")
        return json.loads(payload)


def records(provider, data, lang):
    if not isinstance(data, dict) or "error" in data:
        raise ValueError("invalid response")
    if provider == "wikipedia":
        rows = data["query"]["search"]
    elif provider == "wikidata":
        rows = data["search"]
    elif provider == "crossref":
        rows = data["message"]["items"]
    elif provider == "brave":
        rows = data["web"]["results"]
    else:
        rows = data["results"]
    if not isinstance(rows, list):
        raise ValueError("invalid results")
    for row in rows[:5]:
        if not isinstance(row, dict):
            raise ValueError("invalid record")
        if provider == "wikipedia":
            title = row["title"]
            url = f'https://{lang}.wikipedia.org/?curid={int(row["pageid"])}'
        elif provider == "wikidata":
            title = row.get("label") or row["id"]
            if not re.fullmatch(r"Q[0-9]+", row["id"]):
                raise ValueError("invalid entity")
            url = "https://www.wikidata.org/wiki/" + row["id"]
        elif provider == "crossref":
            title = (row.get("title") or [row["DOI"]])[0]
            url = row["URL"]
        else:
            title, url = row["title"], row["url"]
        if not isinstance(title, str) or not title.strip() or not isinstance(url, str):
            raise ValueError("invalid link")
        parts = urlsplit(url)
        if parts.scheme not in ("https", "http") or not parts.hostname or parts.username is not None:
            raise ValueError("unusable URL")
        paid = any(row.get(k) is True for k in ("sponsored", "is_sponsored", "is_ad"))
        yield title[:300], urldefrag(url).url, paid


def discover(query, providers=PUBLIC, lang="en", transport=fetch):
    result = dict(status="blocked", steps=[], leads=[], ranked=[])
    if (not isinstance(query, str) or not 1 <= len(query.strip()) <= 240
            or not isinstance(lang, str) or not re.fullmatch("[a-z]{2}", lang)
            or not isinstance(providers, (tuple, list)) or len(providers) < 2
            or any(p not in SUPPORTED for p in providers) or len(set(providers)) != len(providers)):
        return dict(result, error="Use 2+ distinct supported sources, a short query and two-letter language")
    missing = [KEYS[p] for p in providers if p in KEYS and not os.getenv(KEYS[p])]
    if missing:
        return dict(result, error="Missing configuration", missing=missing)

    def run(p):
        try:
            data = transport(request_for(p, query.strip(), lang))
            return list(records(p, data, lang)), None
        except HTTPError as exc:
            return [], f"HTTP {exc.code}"
        except (OSError, HTTPException, KeyError, ValueError, TypeError, IndexError, OverflowError, RecursionError):
            return [], "unavailable or invalid response"

    leads, flagged = {}, set()
    with ThreadPoolExecutor(max_workers=len(providers)) as pool:
        for p, (rows, error) in zip(providers, pool.map(run, providers)):
            result["steps"].append(dict(provider=p, received=len(rows), error=error,
                                        marked_paid=sum(paid for _, _, paid in rows)))
            for title, url, paid in rows:
                if paid:
                    flagged.add(url)
                by_source = leads.setdefault(url, {})
                by_source.setdefault(p, title)
    if any(s["error"] for s in result["steps"]):
        return result
    result["status"] = "discovery_only"
    result["leads"] = [dict(url=u, sources=leads[u], disclosure="unknown")
                       for u in sorted(leads.keys() - flagged)]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--lang", default="en")
    parser.add_argument("--providers", nargs="+", choices=SUPPORTED, default=PUBLIC)
    options = parser.parse_args()
    report = discover(options.query, options.providers, options.lang)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(2 if report["status"] == "blocked" else 0)
