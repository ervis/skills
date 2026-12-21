---
name: session-time
description: Shows where the time of Claude Code sessions went, as a self-contained HTML report with a bar chart of time per category and a flame-style timeline with one lane for the main agent and one for each sub-agent, plus a short summary with numbers. Splits wall time into the model, each tool, sub-agents, waiting for the human, and unaccounted time, and shows how much agent time went to reading and searching files, editing, running commands, and sub-agents reporting to their parent. Works on one session, a list, a project, or all sessions on this machine, with an optional date range. Use it when the user asks "where did the time go", "why was this session so slow", "what took so long", "how long did the agent spend on grep", "profile this session", "show a timeline of my session", "how much time do my agents spend reading code", "how long did you wait for me", "are my sub-agents worth it", or "analyze my Claude sessions", even if they do not say "report". Not for token use or cost. For an interactive flame graph with each single step, use the `flame-graph` skill.
---

# Session Time

If the `simple-english` skill is available, follow it for everything you write for the user.

Show where the time of agent sessions went, so that the user can decide what to change: the prompts, the tools, the split into sub-agents, or their own response time. A bundled script reads the logs and computes each number. Your work is to choose the sessions, run the script, and say what the numbers mean. Do not compute or estimate a time yourself: the logs overlap in ways that make a quick sum wrong.

This skill is a recipe with one provider: the session logs of Claude Code. It does not read the logs of other agents. [references/claude-code-log.md](references/claude-code-log.md) says what each field of the log means, how it was verified, and where a reader for another format plugs in. Read it only to change the script, or to explain a number that looks wrong.

## Input and output

- **The sessions.** One session, a list, a project, or all sessions on this machine, and a date range if the user gives one. With no choice from the user, use the latest session of the current project. If you run in Claude Code, that is usually the session you are in now: say so.
- **The report.** One HTML file in `<data>/session-time/`, with no network access. `<data>` is the `data` setting of `~/.ezskills/config/init.md`, or `~/.ezskills/data` if it is not set. The name comes from the selection, so a new run on the same selection replaces the old report.
- **The summary.** The script prints it. You turn it into a short reply.
- **Side effects.** Only the report file. The script does not change the logs.
- **Privacy.** The report has previews of prompts, commands, and file paths. Keep it on this machine, unless the user asks to share it.

## Steps

### 1. Run the script

It needs Python 3.9 or later, and no packages. Give it one selection:

```sh
python3 -I <skill dir>/scripts/session_time.py --out-dir "<data>/session-time" [selection]
```

| Selection | Sessions |
|---|---|
| nothing | the latest session of the current project |
| `<id or .jsonl path> ...` | one or more sessions; the start of an id is enough |
| `--project [path]` | every session of a project; the current one without a path |
| `--all` | every session on this machine |
| `--since` and `--until YYYY-MM-DD` | added to one of the last two: only the sessions that were active in these days, each one in full |

A project is one folder path, so each git worktree is a project of its own. Repeat `--project` to join them.

If the script cannot write to the folder, tell the user to run the `setup` skill, and stop. If it finds no session, say which folder it searched.

### 2. Read the result

The summary has two measures. Do not mix them in one sentence, because they answer different questions:

- **Wall time** is what the user lived through. It follows the main agent, and each moment counts once, so the categories add up to the wall time of the session. Use it for "why did this take so long".
- **Agent time** is the work of all agents. Parallel work counts in full, so it can be more than the wall time. Waits are not in it. Use it for "what do my agents spend their effort on".

**Activity** answers "how long did it spend to understand the codebase", with the line "Reading and searching files". A search runs in milliseconds, but the model takes seconds to ask for it. So each tool call also carries the model time that produced it. Give the total, and say how much of it was the tool itself.

Before you explain a number, check what can make it misleading:

- **Waiting for the human** includes nights and breaks. When it is large, compare the other categories with the working time, not with the wall time.
- **One very long span** can mean that the machine slept, or that a command hung. Look at the "Longest single spans" lines.
- **Reading time is an estimate.** It is too high for the codebase alone, because it has every file that was read, such as notes and logs. It is also too low, because a command that reads and also runs something else counts as running commands.
- **Background commands** are not in the time of commands. The wait for one is in "Waiting for background work", or in the time of the sub-agent that waited.
- **Limits of this data** in the summary: repeat each one that touches your conclusion.
- **Many sessions:** sessions can run at the same time, and one session can start another. Their wall times add up to more than the clock time, which the summary also gives. Compare the days on which they started with the range that the user asked for: older logs can be gone.

The script measures where time went, not if it was well spent. It does not know if an agent read a file that another one had read, or if its work was used. When the user asks about waste or about the worth of the sub-agents, give what the summary shows: when each one started, whether they ran at the same time, and how long each one read. Say that the rest is not measured, and offer to look into the logs for it.

### 3. Reply

Keep it short. The report has the details:

1. The answer to the question, with its number. With no question, the one or two largest uses of working time.
2. The three to five largest categories, with time and share, and the measure that you used.
3. What the user can change, if the numbers support it, marked as your inference. For example, long waits on one command, or sub-agents that ran one after the other.
4. The path of the report, and that it opens in a browser.

Done when each time in the reply is in the output of the script, and the reply has the path of the report. If the user asked for more than the script measures, and you looked into the logs yourself, mark those numbers as your own count.

## The session as a trace file

`scripts/session_to_trace.py` writes one session as a trace file in the Chrome Trace Event format, for another tool to read. The `flame-graph` skill uses it.

```sh
python3 -I <skill dir>/scripts/session_to_trace.py --out-dir "<data>/session-time" [session id or .jsonl path]
```

It prints the path of the file, `<session id>.trace.json`. The work in it adds up to the agent time of the report. The file has more private data than the report: full commands, and the first part of each result.

## How each moment is counted

The rules for wall time, in order. The first one that applies takes the moment:

1. **The model** is working on a response: from the request to the last output. It is split into waiting for the first output, thinking, writing text, and writing tool calls. A tool that already runs in that time does not count.
2. **A tool** is running. When several run, the moment goes to the one that ends last, because the agent waits for it. A question to the human counts as waiting for the human. A sub-agent in the foreground counts as sub-agents.
3. **A sub-agent** is working while the main agent does nothing.
4. **Waiting,** by what ended the gap: a prompt from the human, or a message from background work or another session.
5. **Unaccounted:** the rest, such as hooks and the work of the harness between a tool result and the next request.

A session runs from its first prompt or work to the end of its last work. The time after that, when the session was only open, does not count.

Each sub-agent has its own lane, counted by the same rules, from its first prompt to its end. A gap in it that ends with a message from its parent is idle time, not work.

For agent time, each model response and each tool call counts in full, in each agent. The model time of a response is split between its tool calls: each call gets the time to write its own input, and an equal share of the rest. A response with no tool call is an answer to the user, or, in a sub-agent, a report to its parent.

A shell command counts as reading and searching only when each program in it reads or searches. If one program does something else, the command counts as running commands, under the name of that program.

What the log does not show:

- A prompt that another program types into the terminal looks like the human.
- When the user stops a response before its first output and sends a changed prompt, the log does not say when they stopped. That time counts as waiting for the human.
- Older logs do not record approvals. There, the time of a tool can include the wait for an approval. The script counts these calls and says so.
