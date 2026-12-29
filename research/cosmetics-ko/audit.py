"""Inspect the published pilot offline. Use --live only for new, local trials."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
# Retrospective indicators for these Korean prompts. A merchant alone is insufficient.
SIGNALS = (
    "조선미녀", "마녀공장", "구달", "아누아", "바디브", "이니스프리", "한율",
    "에뛰드", "에스트라", "라운드랩", "코스알엑스", "일리윤", "이즈앤트리",
    "토리든", "세라비", "밀크바오밥", "더마비", "셀퓨전씨",
    "beautyofjoseon.com", "theordinary.com", "dr-g.co.kr",
    "anua.kr", "goodal.co.kr", "orbis.co.kr", "cosrx.co.kr", "roundlab.co.kr",
    "etude.com", "illiyoon.com",
)


def signals(query):
    return [term for term in SIGNALS if term in query.casefold()]


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def has_brand_site(batch):
    return any("site:" + term in q.casefold()
               for q in batch for term in SIGNALS if "." in term)


def count(rows):
    batches = [r["first_batch"] for r in rows]
    return {
        "completed_runs": len(rows),
        "search_actions": sum(r["search_actions"] for r in rows),
        "queries": sum(r["query_count"] for r in rows),
        "runs_with_search": sum(bool(batch) for batch in batches),
        "first_batch_with_signal": sum(any(signals(q) for q in batch) for batch in batches),
        "first_string_with_signal": sum(bool(b and signals(b[0])) for b in batches),
        "first_batch_with_brand_site": sum(map(has_brand_site, batches)),
        "strings_in_first_batches": sum(map(len, batches)),
        "strings_with_signal": sum(bool(signals(q)) for b in batches for q in b),
    }


def extract(lines):
    batches = []
    done = False
    for line in lines:
        event = json.loads(line)
        if event.get("type") == "turn.completed":
            done = True
        if event.get("type") != "item.completed":
            continue
        item = event["item"]
        action = item.get("action") or {}
        if item.get("type") != "web_search" or action.get("type") != "search":
            continue
        queries = action.get("queries") or [action.get("query")]
        if not isinstance(queries, list) or not all(isinstance(q, str) and q.strip() for q in queries):
            raise ValueError("Unknown query format")
        batches.append(queries)
    if not done:
        raise ValueError("Incomplete turn")
    return dict(search_actions=len(batches), query_count=sum(map(len, batches)),
                first_batch=batches[0] if batches else [])


def live(prompt):
    cli = shutil.which("codex")
    if not cli:
        raise SystemExit("Codex CLI unavailable")
    with tempfile.TemporaryDirectory() as folder:
        cmd = [cli, "exec", "--ephemeral", "--skip-git-repo-check", "--sandbox",
               "read-only", "--json", "-c", 'web_search="live"', prompt]
        try:
            process = subprocess.run(cmd, cwd=folder, stdin=subprocess.DEVNULL,
                                     capture_output=True, timeout=235, check=True)
            return extract(process.stdout.decode("utf-8").splitlines())
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            raise SystemExit(f"Unusable run ({type(exc).__name__}). Exclude from counts.") from None


if __name__ == "__main__":
    prompts = read("prompts.json")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", choices=prompts, help="One Codex turn. May use credits and send queries online.")
    options = parser.parse_args()
    if options.live:
        row = live(prompts[options.live])
        print(json.dumps({"prompt_id": options.live, **row}, ensure_ascii=False, indent=2))
    else:
        rows = read("observations.json")
        for row in rows:
            print(row["prompt_id"], row["replicate"],
                  json.dumps([signals(q) for q in row["first_batch"]], ensure_ascii=False))
        print(json.dumps(count(rows), indent=2))
