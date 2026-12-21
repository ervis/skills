---
name: flame-graph
description: Makes an interactive flame graph, linked to a table, from a Claude Code session or from any trace file, as one HTML file that works offline. Click, zoom, drag, search, focus on a span, group and sort the table, and see the command and result of each step, in the style of the Datadog trace view. Also prints a text summary with the totals, the longest spans, and the errors, for an agent to read. Reads the Chrome Trace Event format (JSON), which clang -ftime-trace and other tools write, and has the reference to write such a file from other timed data, for example a CI run, a build, a test suite, or a slow request. Use it when the user says "flame graph", "flame chart", "show this session as a flame graph", "visualize this trace", "open this trace.json", "show me the spans", "a timeline I can zoom", "something like Datadog", "what ran in parallel", or gives timed steps and wants to see where the time went. For a short answer about the time of sessions, or for many sessions at once, use session-time. Not for CPU sample profiles (perf, pprof, folded stacks).
---

# Flame Graph

If the `simple-english` skill is available, follow it for everything you write for the user.

Turn timed work into a page that the user can explore, and into numbers that you can read. The work is in two steps with a file between them, so that each new source of data needs only a new way to write the file:

```
session, CI run, build ... -> trace file (JSON) -> trace_to_report.py -> HTML for the user, summary for you
```

## Input and output

- **Input.** A Claude Code session, a trace file, or other data with start times and durations. With no choice from the user, use the latest session of the current project, and say so.
- **The trace file.** Chrome Trace Event format, with optional extra fields. [references/trace-format.md](references/trace-format.md) has them. Read it only to write a trace file yourself, or when a file does not show what you expect.
- **The report.** One HTML file with no network access, next to the trace file unless you give `--out`. A new run replaces it.
- **Where files go.** `<data>/session-time/` for a session, `<data>/flame-graph/` for a trace file that you write or for the report of a file in a folder that the user owns. `<data>` is the `data` setting of `~/.ezskills/config/init.md`, or `~/.ezskills/data` if it is not set.
- **Privacy.** Both files can hold full commands and parts of their output, and so secrets. Keep them on this machine, unless the user asks to share them. Tell the user what is in them before they do.

## Steps

The scripts need Python 3.9 or later, and no packages.

### 1. Get a trace file

**A Claude Code session.** The `session-time` skill reads the session logs. Its folder is next to the folder of this skill:

```sh
python3 -I <skill dir>/../session-time/scripts/session_to_trace.py --out-dir "<data>/session-time" [session id or .jsonl path]
```

It prints the path of the trace file. If the script is not there, tell the user to install `session-time`. Do not read the logs yourself: they overlap in ways that make a quick reading wrong.

**A trace file.** Use it as it is.

**Other data.** Read the reference, and write a small script that turns the data into a trace file. Do not write the events by hand from memory: each time must come from the data. If the data has durations but no start times, say that the order is not known, and ask the user before you make up a timeline.

### 2. Make the report

```sh
python3 -I <skill dir>/scripts/trace_to_report.py <trace.json> [--out <file.html>]
```

It prints the summary and the path of the report. Open the report in the browser of the user if the machine has a screen. If you cannot, give the path.

### 3. Read the summary

- **From start to end** is the clock time. **Work** adds up the time of each span itself, without its children, so parallel work counts in full and work can be more than the clock time. Say which one you use.
- Containers and waits are not in the work, but only if the file marks them. In a file from another tool, a span that waits counts as work.
- **"Left out"** names events that the script did not read. If there are many, say that the report is not complete.
- To answer a question that the summary does not, read the trace file with a short script. Do not read the HTML: it has the same data in a form that is harder to read.

### 4. Reply

Keep it short. The page has the details:

1. The answer to the question, with its number. With no question, the one or two largest uses of time.
2. The path of the report.
3. One or two things to try in it that fit the question. For example: click a sub-agent to limit the table to it, click a row to light up its spans, or search for `duration:>60s`.
4. That the file has private data, if it comes from a session.

Done when the report exists and each time in the reply is in the output of the script.
