#!/usr/bin/env python3
"""Write a Claude Code session as a trace file, in the Chrome Trace Event format.

Usage: session_to_trace.py [SESSION] [--out-dir DIR]

SESSION is an id, the start of an id, or a .jsonl path. Default: the latest
session of the current project. Writes DIR/<session id>.trace.json and prints
its path. The file has full commands and parts of their results: it is private.
"""

import argparse
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))  # python3 -I leaves this folder out
import session_time as st  # noqa: E402

KINDS = {"model": "Model", "explore": "Read and search", "edit": "Edit", "tool": "Other tools",
         "agents": "Agent call", "wait": "Waiting"}
INPUT_LIMIT, RESULT_LIMIT = 3000, 1500


def shorten(content, limit):
    if isinstance(content, list):
        content = "\n".join(b.get("text") or "[%s]" % b.get("type") if isinstance(b, dict) else str(b) for b in content)
    content = "" if content is None else str(content)
    return content if len(content) <= limit else "%s\n… (%d more characters)" % (content[:limit], len(content) - limit)


def read_calls(path):
    """The input, the result, and the error of each tool call. The reader keeps only a preview."""
    calls = {}
    for log in [path, *sorted((path.with_suffix("") / "subagents").rglob("*.jsonl"))]:
        with open(log, "rb") as handle:
            for raw in handle:
                if st.SKIP.match(raw) or b'"tool_' not in raw:
                    continue
                try:
                    row = json.loads(raw)
                    content = row["message"]["content"] if row["type"] in ("user", "assistant") else None
                except (ValueError, KeyError, TypeError):
                    continue
                for block in content if isinstance(content, list) else []:
                    if block.get("type") == "tool_use":
                        given = block.get("input") or {}
                        text = given.get("command") or json.dumps(given, indent=1, ensure_ascii=False)
                        calls.setdefault(block["id"], {})["input"] = shorten(text, INPUT_LIMIT)
                    elif block.get("type") == "tool_result":
                        calls.setdefault(block["tool_use_id"], {}).update(
                            result=shorten(block.get("content"), RESULT_LIMIT), error=bool(block.get("is_error")))
    return calls


class Trace:
    def __init__(self, zero):
        self.zero, self.spans, self.threads = zero, [], {}

    def add(self, name, kind, start, end, parent, thread, agent, program=None, **args):
        labels = {"Agent": agent, **({"Shell program": program} if program else {})}
        self.spans.append({
            "name": name, "cat": kind, "ph": "X", "ts": (start - self.zero) * 1000, "dur": (end - start) * 1000,
            "pid": 1, "tid": thread,
            "args": {"id": len(self.spans) + 1, "parent": parent, "labels": labels, **{k: v for k, v in args.items() if v}}})
        return len(self.spans)


def build(path):
    """Session > turns > steps > model blocks and tool calls. Sub-agents hang under the session."""
    session = st.read_claude_code(path)
    if session is None:
        sys.exit("No work in %s." % path)
    result, calls = st.analyse(session), read_calls(path)
    trace, call_spans, roots = Trace(result["start"]), {}, []
    main = session.lanes[0]
    for number, lane in enumerate(session.lanes):
        thread, agent = (number + 1) * 100, lane.name
        trace.threads[thread] = agent
        root = trace.add(session.title if lane is main else agent, "Session" if lane is main else "Sub-agent",
                         lane.start, result["end"] if lane is main else lane.end, roots[0] if roots else 0,
                         thread, agent, container=True, layer=int(lane is not main))
        roots.append(root)

        # A turn runs from a prompt to the end of the work that it started.
        turns = []
        prompts = [m for m in lane.marks if m.leaf != st.CUT_OFF]
        for mark, following in zip(prompts, prompts[1:] + [None]):
            until = following.time if following else lane.end + 1
            ends = [s.end for s in lane.spans if mark.time <= s.start < until and s.leaf != st.COMPACTION]
            if ends:
                turns.append((mark.time, until, trace.add(
                    mark.preview or "Turn", "Turn", mark.time, max(mark.time, min(max(ends), until)), root, thread, agent,
                    container=True, input=mark.preview)))

        steps = {}
        for span in lane.spans:
            if span.step is not None:
                steps.setdefault(span.step, []).append(span)
            elif span.end > span.start:
                trace.add(span.leaf[1], "Model", span.start, span.end, root, thread, agent)
        for spans in steps.values():
            tools = [s for s in spans if s.kind == "tool"]
            names = dict.fromkeys("Agent" if s.leaf == st.AGENTS else s.leaf[1].split(" (")[0] for s in tools)
            begin = min(s.start for s in spans)
            turn = next((t for a, b, t in turns if a <= begin < b), root)
            step = trace.add(", ".join(names) or "Answer", "Step", begin, max(s.end for s in spans), turn, thread, agent,
                             container=True)
            ends = []
            for span in spans:
                if span.kind == "model":
                    if span.end > span.start:
                        trace.add(span.leaf[1], "Model", span.start, span.end, step, thread, agent, detail=span.preview)
                    continue
                # Other viewers need a thread for each tool that runs next to another one.
                row = next((i for i, e in enumerate(ends) if e <= span.start), len(ends))
                ends[row:row + 1] = [span.end]
                trace.threads.setdefault(thread + row + 1, "%s, tools %d" % (agent, row + 1))
                more = calls.get(span.own, {})
                # The time of an agent call is in the lane of the sub-agent. A question waits for the human.
                call_spans[span.own] = trace.add(
                    "Agent (start or wait)" if span.leaf == st.AGENTS else span.leaf[1], KINDS[span.leaf[0]],
                    span.start, span.end, step, thread + row + 1, agent, span.program, detail=span.preview,
                    input=more.get("input"), result=more.get("result"), error=more.get("error"),
                    note="No result in the log" if span.open else None, wait=span.leaf in (st.AGENTS, st.HUMAN))
        for a, b, leaf in lane.wall:
            if leaf == st.CUT_OFF:
                trace.add(leaf[1], "Model", a, b, root, thread, agent)
            elif leaf[0] == "wait" and not any(s.leaf == leaf and s.start < b and s.end > a for s in lane.spans):
                trace.add(leaf[1], "Waiting", a, b, root, thread, agent, wait=True)
    for lane, root in zip(session.lanes[1:], roots[1:]):
        if lane.parent in call_spans:
            trace.spans[root - 1]["args"]["startedBy"] = call_spans[lane.parent]

    work = sum(s["dur"] for s in trace.spans if not s["args"].get("container") and not s["args"].get("wait"))
    assert work == sum(result["agent"].values()) * 1000, "the trace does not add up to the agent time"
    names = [{"name": "process_name", "ph": "M", "pid": 1, "tid": 0, "args": {"name": session.title}}]
    names += [{"name": "thread_name", "ph": "M", "pid": 1, "tid": t, "args": {"name": n}} for t, n in trace.threads.items()]
    return {"displayTimeUnit": "ms", "traceEvents": names + trace.spans, "otherData": {
        "title": session.title, "startedAt": result["start"], "source": "Claude Code session " + session.id,
        "kinds": ["Model", "Read and search", "Edit", "Other tools", "Agent call"]}}


def main():
    parser = argparse.ArgumentParser(description="Write a Claude Code session as a trace file.")
    parser.add_argument("session", nargs="?", metavar="SESSION")
    parser.add_argument("--out-dir", default="~/.ezskills/data/session-time")
    parser.add_argument("--logs", metavar="DIR", default=os.path.join(
        os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude", "projects"))
    args = parser.parse_args()
    logs = Path(args.logs).expanduser()
    if args.session:
        path = st.find_session(logs, args.session)
    else:
        files = sorted(st.project_folder(logs, ".").glob("*.jsonl"), key=lambda f: f.stat().st_mtime)
        path = files[-1] if files else sys.exit("No session for this project in %s." % logs)
    trace = build(path)
    out = Path(args.out_dir).expanduser() / (path.stem + ".trace.json")
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(trace, ensure_ascii=False), encoding="utf-8")
    except OSError as error:
        sys.exit("Cannot write the trace: %s" % error)
    print(out)


if __name__ == "__main__":
    main()
