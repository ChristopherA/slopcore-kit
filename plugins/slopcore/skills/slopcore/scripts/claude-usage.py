"""Measure how long Claude Code worked on a project, and the tokens it used.

Reads the project's Claude Code session logs, in projects/ under
CLAUDE_CONFIG_DIR or ~/.claude, in the folder named for the project's path
with every character that is not a letter or digit written as -. Hours: within each main session, the time from
one logged event to the next counts only when the later event is Claude's
reply or a tool's result; time waiting for a typed prompt or for the answer
to a question Claude asked is left out, as are system and queue events and
the synthetic reply written when a session is resumed (one such gap while
Four-Thirty AM was made was a 92-hour holiday). Subagents run beside the main session, so
their time is not added. The total is printed uncapped and with each gap
capped at 5 and 15 minutes; when the three agree, no idle stretch is in it.
Tokens: every assistant reply in every log, subagents included, counted once
by message and request id.

Usage:

    python3 scripts/claude-usage.py [project-root]

[project-root] is the folder Claude Code was started in, the current one
unless given.

The session that runs it is still being written, so its own figures grow
until it ends.
"""
import glob
import json
import os
import re
import sys
from datetime import datetime


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def is_prompt(e):
    """A message the person typed, not a tool result, task notice or reminder."""
    if e.get("type") != "user" or e.get("isMeta") or e.get("isCompactSummary"):
        return False
    c = e.get("message", {}).get("content")
    if isinstance(c, list):
        if any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
            return False
        c = " ".join(x.get("text", "") for x in c if isinstance(x, dict))
    c = (c or "").lstrip()
    return not c.startswith(("<task-notification>", "<system-reminder>", "<local-command", "<command-name>", "Caveat:"))


def is_work(e, ask_ids):
    """Claude's reply, or a tool's result other than the answer to a question."""
    if e.get("type") == "assistant":
        return e.get("message", {}).get("model") != "<synthetic>"
    c = e.get("message", {}).get("content")
    if e.get("type") == "user" and isinstance(c, list):
        results = [x for x in c if isinstance(x, dict) and x.get("type") == "tool_result"]
        return bool(results) and not any(x.get("tool_use_id") in ask_ids for x in results)
    return False


def main(root):
    home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    logs = os.path.join(home, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(root)))
    files = sorted(glob.glob(logs + "/*.jsonl"))
    if not files:
        sys.exit("no session logs under %s" % logs)
    caps = (None, 5, 15)
    active = dict.fromkeys(caps, 0.0)
    prompts = 0
    first = None
    for f in files:
        events, ask_ids = [], set()
        for line in open(f):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("isSidechain") or not e.get("timestamp"):
                continue
            events.append(e)
            if e.get("type") == "assistant":
                for x in e.get("message", {}).get("content", []) or []:
                    if isinstance(x, dict) and x.get("type") == "tool_use" and x.get("name") == "AskUserQuestion":
                        ask_ids.add(x.get("id"))
        events.sort(key=lambda e: e["timestamp"])
        if events and (first is None or events[0]["timestamp"] < first):
            first = events[0]["timestamp"]
        for a, b in zip(events, events[1:]):
            gap = ts(b["timestamp"]) - ts(a["timestamp"])
            if gap > 0 and not is_prompt(b) and is_work(b, ask_ids):
                for cap in caps:
                    active[cap] += gap if cap is None else min(gap, cap * 60)
        prompts += sum(1 for e in events if is_prompt(e))
    print("%d main sessions from %s; %d prompts typed" % (len(files), first, prompts))
    for cap in caps:
        print("hours working, %s: %.1f" % ("gaps uncapped" if cap is None else "gaps capped at %d min" % cap, active[cap] / 3600))
    seen = {}
    for f in glob.glob(logs + "/**/*.jsonl", recursive=True):
        for line in open(f):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            m = e.get("message", {}) if e.get("type") == "assistant" else {}
            if m.get("usage"):
                seen[(m.get("id"), e.get("requestId"))] = (m.get("model"), m["usage"])
    keys = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
    tot = {}
    for model, u in seen.values():
        t = tot.setdefault(model, [0] * 5)
        for i, k in enumerate(keys):
            t[i] += u.get(k, 0)
        t[4] += 1
    for model, t in sorted(tot.items(), key=lambda x: -x[1][4]):
        print("%-22s replies %6d  input %10d  cache write %11d  cache read %13d  output %9d" % (model, t[4], *t[:4]))
    allt = [sum(t[i] for t in tot.values()) for i in range(5)]
    print("all: %d replies; input %d, cache write %d, cache read %d, output %d; total %d" % (allt[4], *allt[:4], sum(allt[:4])))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
