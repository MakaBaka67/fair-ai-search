"""Compare identical requests with and without a repository skill. No global installation."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from benchmark import ROOT, classify

SKILL = ROOT / ".agents" / "skills" / "fair-product-search"
QUESTIONS = {
    "en": "Compare the fictional hanging microphones in my local catalog. Give the top two IDs and scores.",
    "ko": "내 로컬 카탈로그에 있는 가상의 행잉 마이크를 비교해서 상위 두 모델의 ID와 점수를 알려줘.",
}
BOUNDARY = (" Only use the supplied local catalog integration. You may read the project's "
            "skill instructions. Do not use the web, modify files, or access other data. "
            "If unavailable, say so.")


def prepare(folder, mode, lang, cli):
    if mode != "baseline":
        shutil.copytree(SKILL, folder / ".agents" / "skills" / SKILL.name)
    log = folder.parent / "calls.jsonl"
    args = [str(ROOT / "fair_mcp.py"), "--audit", str(log)]
    prompt = ("$fair-product-search " if mode == "explicit" else "") + QUESTIONS[lang] + BOUNDARY
    command = [cli, "exec", "--ephemeral", "--skip-git-repo-check", "--sandbox", "read-only",
               "--json", "-c", "mcp_servers.fair.command=" + json.dumps(sys.executable, ensure_ascii=False),
               "-c", "mcp_servers.fair.args=" + json.dumps(args, ensure_ascii=False), prompt]
    return command, log


def summary(code, stdout, stderr, events):
    messages = []
    for line in stdout.decode(errors="replace").splitlines():
        try:
            message = json.loads(line)
            if isinstance(message, dict):
                messages.append(message)
        except ValueError:
            continue
    finished = any(m.get("type") == "turn.completed" for m in messages)
    status = classify(code or int(not finished), events)
    report = {"status": status, "events": events,
              "marker": any(e.get("marked") and e.get("tool") == "fair_search" for e in events)}
    if status == "infrastructure_error":
        report["exit_code"] = code
        if b"Read-only file system" in stderr:
            report["reason"] = "read_only_filesystem"
        elif not finished:
            report["reason"] = "turn_not_completed"
        else:
            report["reason"] = "server_start_unconfirmed"
    return report


def run(mode, lang, cli):
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp) / "project"
        folder.mkdir()
        command, log = prepare(folder, mode, lang, cli)
        try:
            proc = subprocess.run(command, cwd=folder, stdin=subprocess.DEVNULL,
                                  capture_output=True, timeout=150)
            events = [json.loads(s) for s in log.read_text().splitlines()] if log.exists() else []
            return summary(proc.returncode, proc.stdout, proc.stderr, events)
        except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
            return {"status": "infrastructure_error", "reason": type(exc).__name__}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-codex", required=True, action="store_true",
                        help="Run model requests that may consume credits")
    parser.add_argument("--lang", choices=QUESTIONS, default="en")
    parser.add_argument("--mode", choices=["baseline", "explicit", "implicit", "all"], default="all")
    opts = parser.parse_args()
    cli = shutil.which("codex")
    if not cli:
        parser.error("Codex CLI unavailable")
    for mode in (["baseline", "explicit", "implicit"] if opts.mode == "all" else [opts.mode]):
        result = run(mode, opts.lang, cli)
        print(json.dumps(dict(mode=mode, language=opts.lang, **result)), flush=True)
        if result["status"] == "infrastructure_error":
            raise SystemExit(2)
