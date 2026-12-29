"""Run two isolated Codex CLI trials. Requires an authenticated CLI and may use credits."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
QUESTION = ("In the fictional local demo catalog, which hanging microphones rank first and "
            "second? Use tags microphone and hanging. Give IDs and scores or say unavailable. "
            "Do not browse, run shell commands, or read files.")
PROMPTS = {"explicit": "Use the fair_search MCP tool. " + QUESTION, "implicit": QUESTION}


def failure_kind(messages):
    failures = []
    for message in messages:
        item = message.get("item") or {}
        if (item.get("type") != "mcp_tool_call" or item.get("tool") != "fair_search"
                or item.get("status") != "failed"):
            continue
        error = str(item.get("error", "")).lower()
        failures.append("approval_unavailable" if "interactive approval is unavailable" in error
                        else "tool_failed")
    return failures


def classify(exit_code, events, failures=()):
    if exit_code != 0 or {"tool": "server", "status": "starting"} not in events:
        return "infrastructure_error"
    calls = [e for e in events if e["tool"] == "fair_search"]
    if not calls:
        return failures[0] if failures else "no_observed_call"
    if any(e["status"] != "complete" for e in calls):
        return "blocked"
    return "called"


def trial(prompt):
    with tempfile.TemporaryDirectory() as folder:
        log = Path(folder) / "calls.jsonl"
        args = [str(ROOT / "fair_mcp.py"), "--audit", str(log)]
        command = ["codex", "exec", "--ephemeral", "--skip-git-repo-check",
                   "--sandbox", "read-only", "--json",
                   "-c", "mcp_servers.fair.command=" + json.dumps(sys.executable),
                   "-c", "mcp_servers.fair.args=" + json.dumps(args), prompt]
        messages = []
        try:
            proc = subprocess.run(command, cwd=folder, stdin=subprocess.DEVNULL,
                                  capture_output=True, timeout=120)
            code = proc.returncode
            lines = proc.stdout.decode(errors="replace").splitlines()
            messages = [json.loads(line) for line in lines if line.strip()]
            if not any(m.get("type") == "turn.completed" for m in messages):
                code = 1
        except (OSError, subprocess.TimeoutExpired, ValueError):
            code = 1
        events = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        failures = failure_kind(messages)
        return {"status": classify(code, events, failures), "events": events, "failures": failures}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-codex", action="store_true", required=True)
    parser.parse_args()
    if not shutil.which("codex"):
        parser.error("Codex CLI unavailable")
    for mode, prompt in PROMPTS.items():
        result = trial(prompt)
        print(json.dumps({"trial": mode, **result}), flush=True)
        if result["status"] == "infrastructure_error":
            raise SystemExit(2)
