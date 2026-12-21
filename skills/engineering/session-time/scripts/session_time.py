#!/usr/bin/env python3
"""Show where the time of Claude Code sessions went.

Usage:
  session_time.py                          the latest session of the current project
  session_time.py SESSION [SESSION ...]    session ids (or unique prefixes) or .jsonl paths
  session_time.py --project [PATH]         every session of a project (default: current)
  session_time.py --all                    every session on this machine
  add --since / --until YYYY-MM-DD to keep the sessions that were active in a date range

Writes one self-contained HTML report to --out-dir and prints a text summary.
Reads the logs only. Uses only the Python standard library.

Layout: read_claude_code() turns one log format into Lanes of Spans and Marks.
Everything after it knows nothing about the format, so another agent's log
needs only another reader that returns the same thing.
"""

import argparse
import json
import os
import re
import shlex
import sys
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

# ---------------------------------------------------------------- categories

# Every leaf category belongs to one group. The group gives the colour.
GROUPS = {
    "model": "Model",
    "explore": "Read and search tools",
    "edit": "Edit tools",
    "tool": "Other tools",
    "agents": "Sub-agents",
    "wait": "Waiting",
    "none": "Unaccounted",
}
FIRST_TOKEN = ("model", "Model: waiting for first output")
THINKING = ("model", "Model: thinking")
TEXT = ("model", "Model: writing text")
TOOL_INPUT = ("model", "Model: writing tool calls")
COMPACTION = ("model", "Model: compaction")
CUT_OFF = ("model", "Model: interrupted, no output logged")
AGENTS = ("agents", "Sub-agents")
HUMAN = ("wait", "Waiting for the human")
BACKGROUND = ("wait", "Waiting for background work or another session")
PARENT = ("wait", "Idle until the parent writes")
UNACCOUNTED = ("none", "Unaccounted")

# What a step was for. A step is one model response and the tool calls in it.
ACTIVITIES = {
    "explore": "Reading and searching files",
    "edit": "Editing files",
    "run": "Running commands",
    "web": "Searching and reading the web",
    "delegate": "Starting and steering sub-agents",
    "report": "Sub-agents reporting to their parent",
    "answer": "Answering the user",
    "other": "Other tools",
    "overhead": "Compaction and interrupted responses",
}
TOOL_ACTIVITY = {
    "Read": "explore", "Grep": "explore", "Glob": "explore", "LS": "explore",
    "LSP": "explore", "NotebookRead": "explore",
    "Edit": "edit", "MultiEdit": "edit", "Write": "edit", "NotebookEdit": "edit",
    "WebFetch": "web", "WebSearch": "web",
    "Agent": "delegate", "Task": "delegate", "SendMessage": "delegate",
    "AskUserQuestion": "answer", "ExitPlanMode": "answer",
}
AGENT_TOOLS = {"Agent", "Task"}
HUMAN_TOOLS = {"AskUserQuestion", "ExitPlanMode"}
REPORT_TOOLS = {"SubagentHandback", "SendMessage"}  # when a sub-agent calls them

NEUTRAL = set("cd pwd echo printf true false : set export unset source . test [ [[ "
              "sleep wait exit return local read shift trap".split())
EXPLORE = set("ls cat bat head tail grep egrep fgrep rg ag find fd tree wc less more "
              "file stat du df diff cmp sort uniq cut tr column awk jq yq nl strings "
              "which type realpath readlink basename dirname sed md5sum sha256sum".split())
EDIT = set("tee touch mkdir mv cp rm rmdir ln chmod chown patch truncate install".split())
GIT_EXPLORE = set("log show diff status blame grep ls-files ls-tree rev-parse branch "
                  "remote describe cat-file shortlog reflog merge-base rev-list".split())
WRAPPERS = set("sudo env time nohup xargs command exec builtin stdbuf nice".split())
KEYWORDS = set("if then else elif fi for while until do done case esac select in { } ! function".split())


def after_env(words):
    """Return the words after `env` and its options.

    The value of an option is not the program, except for -S, whose value is
    the start of the command line. The caller skips the NAME=value words.
    """
    while words and words[0].startswith("-"):
        option, words = words[0], words[1:]
        split = re.match(r"(?:-[i0v]*S|--split-string(?:=|$))(.*)", option, re.S)
        if split:
            value = split[1] or " ".join(words[:1])
            return after_env(value.split() + words[0 if split[1] else 1:])
        if re.match(r"-[i0v]*[uCaP]$|--(unset|chdir|argv0)$", option):
            words = words[1:]
    return words


def classify_shell(command):
    """Return (activity, program) for a shell command line.

    A command line is reading and searching only if every program in it is.
    One other program makes it a run, because that is what the time went to.
    """
    # A here-document body is data, not commands.
    command = re.sub(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?(?:\n\s*\2(?=\s|\)|$)|\Z)",
                     r"\3\n", command, flags=re.S)
    command = re.sub(r"(?m)^\s*#.*$", "", command).replace("\\\n", " ")
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|()<>\n")
    lexer.whitespace, lexer.whitespace_split = " \t\r", True
    lexer.commenters = ""
    try:
        tokens = list(lexer)
    except ValueError:  # quotes that do not balance
        tokens = re.findall(r"[;&|()\n]+|[<>]+|[^\s;&|()<>]+", command)

    commands, words, skip = [], [], False
    for token in tokens + [";"]:
        if skip:  # the target of a redirection
            skip = False
            if words and token not in ("/dev/null", "1", "2") and words[-1] == ">":
                continue
            words = [w for w in words if w != ">"]
        elif token and set(token) <= set("<>&") and set(token) & set("<>"):
            words.append(">" if ">" in token else "<")
            skip = True
        elif token and set(token) <= set(";&|()\n"):
            if words:
                commands.append(words)
            words = []
        else:
            words.append(token)

    found = []
    for words in commands:
        while words and (words[0] in KEYWORDS or os.path.basename(words[0]) in WRAPPERS
                         or re.match(r"\w+=", words[0])
                         or words[0].startswith("-") or words[0] == "timeout"):
            if os.path.basename(words[0]) == "env":
                words = after_env(words[1:])
            elif words[0] == "timeout":
                words = words[1:]
                while words and re.match(r"-|\d", words[0]):
                    words = words[1:]
            else:
                # The header of a loop or a case is a list of words, not a command.
                words = [] if words[0] in ("for", "case", "select") else words[1:]
        if not words or words[0] in "<>":
            continue
        name = os.path.basename(words[0])
        if name == "git":
            args = words[1:]
            while args and args[0].startswith("-"):
                args = args[2:] if args[0] in ("-C", "-c") else args[1:]
            sub = args[0] if args else ""
            found.append(("explore" if sub in GIT_EXPLORE else "run", ("git " + sub).strip()))
        elif name in ("cat", "echo", "printf") and ">" in words:
            found.append(("edit", name + " > file"))
        elif name == "sed" and any(re.match(r"-\w*i|--in-place", w) for w in words[1:]):
            found.append(("edit", "sed -i"))
        elif name in NEUTRAL:
            continue
        elif name in EXPLORE:
            found.append(("explore", name))
        elif name in EDIT:
            found.append(("edit", name))
        else:
            found.append(("run", name))
    for activity in ("run", "edit", "explore"):
        for kind, name in found:
            if kind == activity:
                return activity, name[:40]
    return "run", "shell built-ins"


# --------------------------------------------------------------------- model

class Span:
    """Work of one lane. `kind` is "model" or "tool". Times are integer ms."""
    __slots__ = ("start", "end", "leaf", "kind", "activity", "program", "preview",
                 "step", "own", "open")

    def __init__(self, start, end, leaf, kind, preview="", activity=None, program=None,
                 step=None, own=0, open=False):
        self.start, self.end, self.leaf, self.kind = start, max(start, end), leaf, kind
        self.preview, self.activity, self.program = preview, activity, program
        self.step, self.own, self.open = step, own, open


class Mark:
    """A point that ends a gap: a prompt, or an interruption by the user."""
    __slots__ = ("time", "leaf", "preview")

    def __init__(self, time, leaf, preview=""):
        self.time, self.leaf, self.preview = time, leaf, preview


class Lane:
    """One agent: the main agent or a sub-agent."""

    def __init__(self, name, parent=None, depth=0):
        self.name, self.parent, self.depth = name, parent, depth
        self.id = None
        self.spans, self.marks = [], []
        self.start = self.end = 0
        self.wall = []  # [(start, end, leaf)], with no gap and no overlap


class Session:
    def __init__(self, sid):
        self.id, self.title, self.project = sid, "", ""
        self.lanes = []  # the main agent first
        self.bad_lines = 0
        self.approval_unseen = 0  # calls whose time can include a wait for approval
        self.notes = []


# ---------------------------------------------------- reader for Claude Code

# Large or timeless records. Their "type" comes first, so they are skipped
# without parsing, which is most of the bytes of a log.
SKIP = re.compile(
    rb'\{"type":"(?:data-flow-records|api-request-blob|api-request-shape|api-request-route'
    rb'|file-history-\w+|last-prompt|mode|permission-mode|session-owner|atis-latch'
    rb'|cost-state|derived-from|pr-link|tools-used|agent-name)"')


def parse_time(text):
    return round(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp() * 1000)


def one_line(value, limit=160):
    text = re.sub(r"\s+", " ", str(value)).strip()
    return text if len(text) <= limit else text[:limit - 1] + "…"


def tool_preview(tool_input):
    if not isinstance(tool_input, dict):
        return one_line(tool_input)
    for key in ("command", "file_path", "pattern", "url", "query", "description", "skill", "path"):
        if tool_input.get(key):  # the folder that a command starts in hides what it does
            return one_line(re.sub(r"^\s*cd \S+\s*(?:&&|;|\n)\s*", "", str(tool_input[key])))
    return one_line(json.dumps(tool_input, ensure_ascii=False)) if tool_input else ""


def read_claude_code_lane(path, lane, session):
    """Read one .jsonl file into the lane, line by line."""
    is_main = lane.parent is None and lane.depth == 0
    requests = {}                  # api-request id -> time
    steps = {}                     # response id -> its blocks
    started, results = {}, {}      # tool call id -> time
    decided_by_user, undecided = set(), set()
    events = []                    # times at which a response can have been asked for
    compactions = []
    custom = ""
    last = 0

    with open(path, "rb") as handle:
        for raw in handle:
            if SKIP.match(raw):
                continue
            try:
                row = json.loads(raw)
                kind = row["type"]
                time = parse_time(row["timestamp"]) if row.get("timestamp") else None
            except (ValueError, KeyError, TypeError, AttributeError):
                session.bad_lines += bool(raw.strip())
                continue

            if kind == "custom-title":
                custom = row.get("customTitle") or custom
            elif kind == "ai-title":  # it changes as the session goes on
                session.title = row.get("aiTitle") or session.title
            if time is None:
                continue
            if kind == "api-request":
                requests[row["id"]] = time
            elif kind == "call-started":
                started[row["toolUseId"]] = time
            elif kind == "system" and row.get("subtype") == "compact_boundary":
                duration = (row.get("compactMetadata") or {}).get("durationMs") or 0
                compactions.append((time - duration, time))
            elif kind == "assistant":
                message = row["message"]
                last = max(last, time)
                key = row.get("requestId") or message.get("id") or row.get("uuid")
                step = steps.setdefault(key, {"ref": row.get("requestRef"), "blocks": []})
                for block in message.get("content") or []:
                    step["blocks"].append((time, block, row))
            elif kind == "user":
                if is_main and not session.project:
                    session.project = row.get("cwd") or ""
                content = (row.get("message") or {}).get("content")
                blocks = content if isinstance(content, list) else []
                tool_results = [b for b in blocks if b.get("type") == "tool_result"]
                last = max(last, time)
                events.append(time)
                if tool_results:
                    source = (row.get("permissionDecision") or {}).get("source") or ""
                    for block in tool_results:
                        results[block["tool_use_id"]] = time
                        if source.startswith("user"):
                            decided_by_user.add(block["tool_use_id"])
                        elif not source:
                            undecided.add(block["tool_use_id"])
                    continue
                text = content if isinstance(content, str) else " ".join(
                    b.get("text", "") for b in blocks if b.get("type") == "text")
                origin = (row.get("origin") or {}).get("kind")
                if row.get("interruptedMessageId") or text.startswith("[Request interrupted"):
                    lane.marks.append(Mark(time, CUT_OFF))
                elif row.get("isCompactSummary") or (row.get("isMeta") and not origin):
                    pass  # written by the harness, nobody waited for it
                elif origin in ("task-notification", "peer"):
                    lane.marks.append(Mark(time, BACKGROUND, one_line(text)))
                else:
                    lane.marks.append(Mark(time, HUMAN if is_main else PARENT, one_line(text)))

    session.title = custom or session.title
    events.sort()
    for step_id, step in steps.items():
        blocks = sorted(step["blocks"], key=lambda b: b[0])
        first, end = blocks[0][0], blocks[-1][0]
        start = requests.get(step["ref"])
        if start is None:  # older logs: the last prompt or tool result before the response
            length = blocks[0][2].get("thinkingDurationMs") or blocks[0][2].get("toolInputStreamMs") or 0
            at = bisect_right(events, first - length)
            start = events[at - 1] if at else first - length
        cursor = min(start, first)
        for time, block, row in blocks:
            if block["type"] == "tool_use":
                leaf, length = TOOL_INPUT, row.get("toolInputStreamMs")
                preview = block.get("name", "")
            elif block["type"] in ("thinking", "redacted_thinking"):
                leaf, length, preview = THINKING, row.get("thinkingDurationMs"), ""
            else:
                leaf, length, preview = TEXT, None, one_line(block.get("text", ""))
            begin = cursor if length is None else max(cursor, time - length)
            if begin > cursor:
                waited = FIRST_TOKEN if cursor == min(start, first) else leaf
                lane.spans.append(Span(cursor, begin, waited, "model", step=step_id))
            own = block.get("id") if block["type"] == "tool_use" else None
            lane.spans.append(Span(begin, time, leaf, "model", preview, step=step_id, own=own))
            cursor = max(cursor, time)

        for time, block, row in blocks:
            if block["type"] != "tool_use":
                continue
            call, name = block["id"], block.get("name", "?")
            finish = results.get(call)
            begin = started.get(call)
            if begin is None:  # a call starts when the response ends, unless it is done before
                begin = time if finish is not None and finish < end else end
            activity, program = TOOL_ACTIVITY.get(name, "other"), None
            label, group = name, activity if activity in ("explore", "edit") else "tool"
            if name == "Bash":
                activity, program = classify_shell(str(block["input"].get("command", "")))
                label = {"explore": "Bash (read and search)", "edit": "Bash (edit files)",
                         "run": "Bash (run)"}[activity]
                group = activity if activity != "run" else "tool"
            if not is_main and name in REPORT_TOOLS:
                activity = "report"
            leaf = AGENTS if name in AGENT_TOOLS else HUMAN if name in HUMAN_TOOLS else (group, label)
            preview = tool_preview(block.get("input"))
            stop = finish if finish is not None else max(last, begin)
            # A person needs a second or more to approve, so a shorter call did not wait.
            if call not in started and name not in HUMAN_TOOLS and stop - begin >= 1000:
                session.approval_unseen += call in undecided or call in decided_by_user
            if call in decided_by_user and name not in HUMAN_TOOLS and begin > end:
                lane.spans.append(Span(end, begin, HUMAN, "tool", "Approval: " + preview))
            lane.spans.append(Span(begin, stop, leaf, "tool", preview, activity, program,
                                   step_id, call, finish is None))
    for start, end in compactions:
        lane.spans.append(Span(start, end, COMPACTION, "model"))
    lane.spans.sort(key=lambda s: (s.start, s.end))
    lane.marks.sort(key=lambda m: m.time)

    begins = [s.start for s in lane.spans[:1]] + [m.time for m in lane.marks[:1]]
    if not begins or not lane.spans:
        return False
    # A log can begin or end with rows that no agent worked on. Do not count them.
    # Claude Code also compacts a session that stays idle, long after its last turn.
    worked = max([s.end for s in lane.spans if s.leaf is not COMPACTION] + [m.time for m in lane.marks])
    lane.spans = [s for s in lane.spans if s.leaf is not COMPACTION or s.start < worked]
    lane.start = min(begins)
    lane.end = max([s.end for s in lane.spans] + [m.time for m in lane.marks])
    return True


def read_claude_code(path):
    """Read a session log and the logs of its sub-agents. Return a Session or None."""
    path = Path(path)
    session = Session(path.stem)
    main = Lane("Main agent")
    if not read_claude_code_lane(path, main, session):
        return None
    session.lanes.append(main)
    folder = path.with_suffix("") / "subagents"
    for log in sorted(folder.rglob("*.jsonl")) if folder.is_dir() else []:
        meta = {}
        try:
            meta = json.loads(log.with_suffix(".meta.json").read_text())
        except (OSError, ValueError):
            pass
        name = meta.get("description") or log.stem
        lane = Lane("%s (%s)" % (name, meta["agentType"]) if meta.get("agentType") else name,
                    parent=meta.get("toolUseId") or "", depth=meta.get("spawnDepth") or 1)
        lane.id = log.stem
        if read_claude_code_lane(log, lane, session):
            session.lanes.append(lane)
        else:
            session.notes.append("sub-agent log with no work in it: " + log.stem)
    session.lanes[1:] = sorted(session.lanes[1:], key=lambda l: l.start)
    if not session.title:
        prompts = [m.preview for m in main.marks if m.leaf is HUMAN]
        session.title = prompts[0] if prompts else session.id
    session.title = one_line(session.title, 90)
    return session


# --------------------------------------------------------------- attribution

def merge(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        elif end > start:
            merged.append([start, end])
    return merged


def attribute(lane, start, end, agents_busy):
    """Give every ms of [start, end] to exactly one leaf. Fills lane.wall.

    1. The model, while it produces a response.
    2. Else the running tool that finishes last, because the lane waits for it.
    3. Else a sub-agent that works while this lane does nothing.
    4. Else what ended the gap: the human, background work, the parent.
    5. Else unaccounted.
    """
    edges = {start, end}
    opens, closes = defaultdict(list), defaultdict(list)
    for index, span in enumerate(lane.spans):
        a, b = max(span.start, start), min(span.end, end)
        if a < b:
            edges.update((a, b))
            opens[a].append(index)
            closes[b].append(index)
    for a, b in agents_busy:
        if b > start and a < end:
            edges.update((max(a, start), min(b, end)))
    marks = [m for m in lane.marks if start <= m.time <= end]
    edges.update(m.time for m in marks)
    mark_times = [m.time for m in marks]
    # The next start of work after a point. A mark ends a gap only if it comes before it.
    # An idle compaction does not end one: the lane still waits after it.
    begins = sorted(s.start for s in lane.spans if s.end > s.start and s.leaf is not COMPACTION)
    busy_starts = [a for a, _ in agents_busy]

    active, wall = set(), []
    points = sorted(edges)
    for a, b in zip(points, points[1:]):
        active.difference_update(closes.get(a, ()))
        active.update(opens.get(a, ()))
        running = [lane.spans[i] for i in active]
        model = [s for s in running if s.kind == "model"]
        if model:
            leaf = max(model, key=lambda s: s.start).leaf
        elif running:
            leaf = max(running, key=lambda s: (s.end, s.start)).leaf
        else:
            at = bisect_right(busy_starts, a) - 1
            if at >= 0 and agents_busy[at][1] > a:
                leaf = AGENTS
            else:
                leaf = UNACCOUNTED
                mark = bisect_right(mark_times, a)
                work = bisect_right(begins, a)
                if mark < len(marks) and (work == len(begins) or mark_times[mark] <= begins[work]):
                    leaf = marks[mark].leaf
        if wall and wall[-1][2] == leaf and wall[-1][1] == a:
            wall[-1] = (wall[-1][0], b, leaf)
        else:
            wall.append((a, b, leaf))
    lane.wall = wall


def share_steps(lane, is_main):
    """Split the model time of each step between the tool calls that it produced.

    A call gets the time in which its own input was written, and an equal share
    of the rest (first output, thinking, text). A step with no call is an answer.
    Returns [(activity, program, model ms, tool ms, calls)].
    """
    steps = defaultdict(lambda: ([], []))
    rows = []
    for span in lane.spans:
        if span.step is not None:
            steps[span.step][span.kind == "tool"].append(span)
        elif span.leaf is COMPACTION:
            rows.append(("overhead", None, span.end - span.start, 0, 0))
    for model, tools in steps.values():
        total = sum(s.end - s.start for s in model)
        if not tools:
            rows.append(("answer" if is_main else "report", None, total, 0, 0))
            continue
        own = {s.own: s.end - s.start for s in model if s.own}
        rest = total - sum(own.get(t.own, 0) for t in tools)
        for index, tool in enumerate(tools):
            part = rest // len(tools) + (index < rest % len(tools))
            # A question to the human and a running sub-agent are not tool work.
            runtime = 0 if tool.leaf in (HUMAN, AGENTS) else tool.end - tool.start
            rows.append((tool.activity, tool.program, own.get(tool.own, 0) + part, runtime, 1))
    rows.extend(("overhead", None, b - a, 0, 0) for a, b, leaf in lane.wall if leaf == CUT_OFF)
    return rows


def analyse(session):
    """Attribute the time of a session. Return the data that the report shows."""
    lanes = session.lanes
    main = lanes[0]
    start = main.start
    end = max(l.end for l in lanes)
    owner = {s.own: lane for lane in lanes for s in lane.spans if s.kind == "tool" and s.own}
    busy = {}
    for lane in sorted(lanes[1:], key=lambda l: -l.depth):  # children before parents
        children = [i for l in lanes[1:] if l is not lane and l in busy
                    and owner.get(l.parent) is lane for i in busy[l]]
        attribute(lane, lane.start, lane.end, merge(children))
        busy[lane] = merge([a, b] for a, b, leaf in lane.wall if leaf != PARENT)
    attribute(main, start, end, merge(i for spans in busy.values() for i in spans))

    wall, agent_time, calls = defaultdict(int), defaultdict(int), defaultdict(int)
    for a, b, leaf in main.wall:
        wall[leaf] += b - a
    activities, programs = defaultdict(lambda: [0, 0, 0]), defaultdict(lambda: [0, 0, 0, ""])
    lane_data = []
    for lane in lanes:
        lane_leaves = defaultdict(int)
        for a, b, leaf in lane.wall:
            lane_leaves[leaf] += b - a
        lane_agent_time = 0
        for span in lane.spans:
            length = span.end - span.start
            if span.leaf not in (HUMAN, AGENTS):  # sub-agents are counted in their own lane
                agent_time[span.leaf] += length
                lane_agent_time += length
            if span.kind == "tool" and span.step is not None:
                calls[span.leaf] += 1
        reading = 0
        cut = lane_leaves.get(CUT_OFF, 0)
        agent_time[CUT_OFF] += cut
        lane_agent_time += cut
        for activity, program, model, tool, count in share_steps(lane, lane is main):
            reading += model + tool if activity == "explore" else 0
            for table, key in ((activities, activity), (programs, program)):
                if key is not None:
                    table[key][0] += model
                    table[key][1] += tool
                    table[key][2] += count
            if program is not None:
                programs[program][3] = activity
        lane_data.append((lane, lane_leaves, lane_agent_time, reading))

    total = end - start
    # The promise of the report. Integer ms, so these hold exactly or there is a bug.
    assert sum(wall.values()) == total, "wall time does not add up"
    assert all(sum(d.values()) == l.end - l.start or l is main for l, d, _, _ in lane_data)
    assert sum(agent_time.values()) == sum(m + t for m, t, _ in activities.values()), \
        "activities do not add up to agent time"

    return {
        "id": session.id, "title": session.title, "project": session.project,
        "start": start, "end": end, "wall": total,
        "leaves": {k: v for k, v in wall.items() if v}, "agent": {k: v for k, v in agent_time.items() if v},
        "calls": dict(calls), "activities": {k: v for k, v in activities.items() if any(v)},
        "programs": dict(programs), "lanes": lane_data,
        "bad_lines": session.bad_lines, "notes": session.notes,
        "open": sum(s.open for l in lanes for s in l.spans),
        "approval_unseen": session.approval_unseen,
    }


def aggregate(results):
    total = {"wall": 0, "leaves": defaultdict(int), "agent": defaultdict(int),
             "calls": defaultdict(int), "activities": defaultdict(lambda: [0, 0, 0]),
             "programs": defaultdict(lambda: [0, 0, 0, ""])}
    for r in results:
        total["wall"] += r["wall"]
        for key in ("leaves", "agent", "calls"):
            for leaf, value in r[key].items():
                total[key][leaf] += value
        for key in ("activities", "programs"):
            for name, values in r[key].items():
                for i in range(3):
                    total[key][name][i] += values[i]
                if key == "programs":
                    total[key][name][3] = values[3]
    # Sessions can run at the same time. This is the time in which at least one ran.
    total["clock"] = sum(b - a for a, b in merge([r["start"], r["end"]] for r in results))
    total["agents"] = sum(len(r["lanes"]) - 1 for r in results)
    return total


# -------------------------------------------------------------------- output

def duration(ms):
    seconds = ms / 1000
    if seconds < 1:
        return "%d ms" % ms
    if seconds < 60:
        return "%.1f s" % seconds
    minutes, rest = divmod(round(seconds), 60)
    if minutes < 60:
        return "%d min %02d s" % (minutes, rest)
    return "%d h %02d min" % divmod(round(seconds / 60), 60)


def percent(part, whole):
    return "%.1f%%" % (100 * part / whole) if whole else "-"


def calls_text(count):
    return "%d call%s" % (count, "" if count == 1 else "s")


def waiting(leaves):
    return sum(v for leaf, v in leaves.items() if leaf[0] == "wait")


def caveats(results):
    """What the reader must know before trusting the numbers."""
    notes = []
    unseen = sum(r["approval_unseen"] for r in results)
    if unseen:
        notes.append("%d tool call(s) of 1 s or more have no record of their start or approval. Their time "
                     "can include a wait for the human to approve." % unseen)
    unfinished = sum(r["open"] for r in results)
    if unfinished:
        notes.append("%d tool call(s) have no result in the log. They count up to the last row." % unfinished)
    bad = sum(r["bad_lines"] for r in results)
    if bad:
        notes.append("%d line(s) are not valid records and were skipped." % bad)
    notes.extend("%s: %s" % (r["id"][:8], note) for r in results for note in r["notes"])
    return notes


def summary(results, total, scope):
    one = results[0] if len(results) == 1 else None
    wall, agent = total["wall"], sum(total["agent"].values())
    out = []
    if one:
        out.append("Session %s: %s" % (one["id"], one["title"]))
        out.append("Started %s" % datetime.fromtimestamp(one["start"] / 1000).strftime("%Y-%m-%d %H:%M"))
    else:
        out.append("%d sessions (%s)" % (len(results), scope))
        days = [datetime.fromtimestamp(r["start"] / 1000).strftime("%Y-%m-%d") for r in results]
        busiest = max(sorted(set(days)), key=days.count)
        out.append("Started from %s to %s, on %d different days, most on %s (%d)"
                   % (min(days), max(days), len(set(days)), busiest, days.count(busiest)))
    out.append("Wall time %s%s" % (duration(wall), "" if one else " (sum over the sessions; %s of clock time "
               "with at least one session open)" % duration(total["clock"])))
    out.append("Working %s, waiting %s" % (duration(wall - waiting(total["leaves"])),
                                           duration(waiting(total["leaves"]))))
    out.append("Agent time %s, parallel work counted in full, %d sub-agent%s"
               % (duration(agent), total["agents"], "" if total["agents"] == 1 else "s"))

    out.append("\nWall time by category")
    for leaf, value in sorted(total["leaves"].items(), key=lambda i: -i[1])[:14]:
        count = total["calls"].get(leaf)
        out.append("  %14s  %6s  %s%s" % (duration(value), percent(value, wall), leaf[1],
                                          " (%s)" % calls_text(count) if count else ""))
    rest = sorted(total["leaves"].values(), reverse=True)[14:]
    if rest:
        out.append("  %14s  %6s  %d more categories" % (duration(sum(rest)), percent(sum(rest), wall), len(rest)))
    out.append("  %14s  100.0%%  total, equal to the wall time" % duration(sum(total["leaves"].values())))

    out.append("\nAgent time by activity (the tool, plus the model time that produced the call)")
    for key, (model, tool, count) in sorted(total["activities"].items(), key=lambda i: -i[1][0] - i[1][1]):
        out.append("  %14s  %6s  %s (model %s, tools %s, %s)"
                   % (duration(model + tool), percent(model + tool, agent), ACTIVITIES[key],
                      duration(model), duration(tool), calls_text(count)))

    programs = sorted(total["programs"].items(), key=lambda i: -i[1][0] - i[1][1])[:8]
    if programs:
        out.append("\nTop shell programs, same measure")
        for name, (model, tool, count, _) in programs:
            out.append("  %14s  %s (tools %s, %s)" % (duration(model + tool), name, duration(tool), calls_text(count)))

    if one and len(one["lanes"]) > 1:
        agents = one["lanes"][1:]
        alone = sum(b - a for a, b in merge([l[0].start, l[0].end] for l in agents))
        out.append("\nSub-agents, in the order in which they started")
        out.append("  Their times add up to %s. At least one was open for %s."
                   % (duration(sum(l[0].end - l[0].start for l in agents)), duration(alone)))
        for lane, leaves, busy, reading in agents:
            top = max(leaves.items(), key=lambda i: i[1])
            out.append("  %14s  %s: started at %s, agent time %s, reading and searching %s, most in %s (%s)"
                       % (duration(lane.end - lane.start), lane.name, duration(lane.start - one["start"]),
                          duration(busy), duration(reading), top[0][1], duration(top[1])))
    if not one:
        out.append("\nLongest sessions")
        for r in results[:8]:
            out.append("  %14s  %s working  %s  %s" % (duration(r["wall"]),
                       duration(r["wall"] - waiting(r["leaves"])), r["id"][:8], r["title"][:60]))
    longest = sorted(((s.end - s.start, s, r) for r in results for l, *_ in r["lanes"]
                      for s in l.spans if s.leaf not in (HUMAN, AGENTS)), key=lambda i: -i[0])[:3]
    out.append("\nLongest single spans (hours in one can mean that the machine slept)")
    for length, span, r in longest:
        out.append("  %14s  %s%s%s" % (duration(length), span.leaf[1], ": " + span.preview[:70] if span.preview else "",
                                       "" if one else "  [%s]" % r["id"][:8]))
    notes = caveats(results)
    if notes:
        out.append("\nLimits of this data")
        out.extend("  - " + note for note in notes)
    return "\n".join(out)


def rows(leaves):
    return [[g, n, v] for (g, n), v in sorted(leaves.items(), key=lambda i: -i[1]) if v]


def view(data):
    """The part of the data that an aggregate and a session share."""
    return {
        "wall": data["wall"], "leaves": rows(data["leaves"]), "agent": rows(data["agent"]),
        "calls": [[g, n, v] for (g, n), v in data["calls"].items()],
        "activities": [[k, ACTIVITIES[k], *v] for k, v in data["activities"].items()],
        "programs": sorted(([k, *v] for k, v in data["programs"].items()), key=lambda p: -p[1] - p[2])[:25],
    }


def session_data(r):
    """Compact form of a session for the timeline. Times are ms after its start."""
    names, texts = {}, {"": 0}
    zero = r["start"]
    lanes = []
    for lane, leaves, busy, reading in r["lanes"]:
        spans = [[s.start - zero, s.end - s.start, names.setdefault(s.leaf, len(names)),
                  texts.setdefault(s.preview, len(texts)), int(s.kind == "tool"), int(s.open)]
                 for s in lane.spans if s.end > s.start]
        lanes.append({
            "name": lane.name, "depth": lane.depth, "start": lane.start - zero, "end": lane.end - zero,
            "busy": busy, "reading": reading, "leaves": rows(leaves), "spans": spans,
            "wall": [[a - zero, b - a, names.setdefault(leaf, len(names))] for a, b, leaf in lane.wall],
            "prompts": [[m.time - zero, texts.setdefault(m.preview, len(texts)), names.setdefault(m.leaf, len(names))]
                        for m in lane.marks],
        })
    return {**view(r), "notes": caveats([r]), "id": r["id"], "title": r["title"], "project": r["project"], "start": zero,
            "agents": len(r["lanes"]) - 1, "lanes": lanes, "names": list(names), "texts": list(texts)}


def embed(data):
    # "<" must not end the script element or open a comment in it.
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def write_report(results, total, scope, path):
    template = (Path(__file__).resolve().parent.parent / "assets" / "report.html").read_text(encoding="utf-8")
    index = {
        "scope": scope, "groups": GROUPS, "made": round(datetime.now().timestamp() * 1000),
        "total": {**view(total), "clock": total["clock"], "agents": total["agents"],
                  "notes": caveats(results)},
        "sessions": [{"id": r["id"], "title": r["title"], "project": r["project"], "start": r["start"],
                      "wall": r["wall"], "waiting": waiting(r["leaves"]), "agents": len(r["lanes"]) - 1,
                      "agent": sum(r["agent"].values()), "leaves": rows(r["leaves"])} for r in results],
    }
    head, tail = template.split("<!--DATA-->")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as out:
        out.write(head)
        out.write('<script type="application/json" id="index">%s</script>\n' % embed(index))
        for number, r in enumerate(results):  # parsed by the page only when it is opened
            out.write('<script type="application/json" id="s%d">%s</script>\n' % (number, embed(session_data(r))))
        out.write(tail)


# ----------------------------------------------------------------- selection

def project_folder(root, project):
    """Claude Code names the folder of a project after its path."""
    for path in (os.path.abspath(os.path.expanduser(project)), os.path.realpath(os.path.expanduser(project))):
        folder = root / re.sub(r"[^A-Za-z0-9]", "-", path)
        if folder.is_dir():
            return folder
    if (root / project).is_dir() and project not in ("", ".", ".."):
        return root / project
    sys.exit("No Claude Code sessions for the project %s in %s." % (project, root))


def find_session(root, name):
    path = Path(name).expanduser()
    if path.suffix == ".jsonl" and path.is_file():
        if "subagents" in path.parts:
            sys.exit("%s is the log of a sub-agent. Give the session that started it." % name)
        return path
    found = sorted(root.glob("*/%s*.jsonl" % name)) if re.fullmatch(r"[\w-]+", name) else []
    if len(found) == 1:
        return found[0]
    sys.exit("%s matches %d sessions in %s: %s" % (name, len(found), root, ", ".join(f.stem for f in found[:5]))
             if found else "No session %s in %s." % (name, root))


def parse_day(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        raise argparse.ArgumentTypeError("use YYYY-MM-DD, not " + text)


def main():
    parser = argparse.ArgumentParser(description="Show where the time of Claude Code sessions went.")
    parser.add_argument("sessions", nargs="*", metavar="SESSION", help="session id, unique prefix, or .jsonl path")
    parser.add_argument("--project", nargs="?", const=".", action="append", metavar="PATH",
                        help="every session of a project (default: the current folder)")
    parser.add_argument("--all", action="store_true", help="every session on this machine")
    parser.add_argument("--since", type=parse_day, metavar="YYYY-MM-DD")
    parser.add_argument("--until", type=parse_day, metavar="YYYY-MM-DD", help="this day included")
    parser.add_argument("--out-dir", default="~/.ezskills/data/session-time")
    parser.add_argument("--logs", metavar="DIR", help="default: the projects folder of Claude Code",
                        default=os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude", "projects"))
    args = parser.parse_args()
    root = Path(args.logs).expanduser()
    if bool(args.sessions) + bool(args.project) + args.all > 1:
        parser.error("give sessions, --project, or --all, not a mix")

    dated = args.since or args.until
    if args.sessions:
        files = [find_session(root, name) for name in args.sessions]
        scope = "chosen sessions"
        label = files[0].stem if len(files) == 1 else "chosen-%s-and-%d-more" % (files[0].stem[:8], len(files) - 1)
    elif args.all:
        files, scope, label = root.glob("*/*.jsonl"), "all projects", "all"
    else:
        folders = [project_folder(root, p) for p in args.project or ["."]]
        files = [f for folder in folders for f in folder.glob("*.jsonl")]
        scope, label = "project " + ", ".join(f.name for f in folders), "project" + "".join(f.name for f in folders)
    files = list(dict.fromkeys(files))
    latest_only = not (args.sessions or args.all or args.project or dated)
    if latest_only:
        files.sort(key=lambda f: f.stat().st_mtime, reverse=True)

    since = args.since.timestamp() * 1000 if args.since else 0
    until = (args.until + timedelta(days=1)).timestamp() * 1000 if args.until else float("inf")
    results, empty = [], 0
    for file in files:
        if file.stat().st_mtime * 1000 < since:  # nothing was written in the range
            continue
        session = read_claude_code(file)
        if session is None:
            empty += 1
            continue
        result = analyse(session)
        if result["end"] >= since and result["start"] < until:
            results.append(result)
        if latest_only and results:
            break
    if not results:
        sys.exit("No session with work in it matches.")
    results.sort(key=lambda r: -r["wall"])
    if latest_only:
        label = results[0]["id"]
    if dated:
        days = "%s to %s" % (args.since.date() if args.since else "the start",
                             args.until.date() if args.until else "today")
        scope += ", active " + days
        label += "-" + days.replace(" ", "-")

    total = aggregate(results)
    path = Path(args.out_dir).expanduser() / (label[:150] + ".html")
    try:
        write_report(results, total, scope, path)
    except OSError as error:
        sys.exit("Cannot write the report: %s" % error)
    print(summary(results, total, scope))
    if empty and not latest_only:
        print("\nLeft out %d log(s) with no work in them." % empty)
    print("\nReport: %s" % path)


if __name__ == "__main__":
    main()
