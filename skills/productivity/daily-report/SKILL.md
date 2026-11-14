---
name: daily-report
description: Report what the user worked on today, as one flat table built from their Claude Code and Codex agent sessions, the notes they created or edited in their Obsidian vault, and their GitHub PRs and issues (opened, reviewed, commented on, merged). Read-only. Use when the user asks for a daily report, an end-of-day or EOD summary, "what did I work on today", "what have I done today", "summarize my day", "recap today", or input for a standup; also for another single day, such as "what did I do yesterday".
---

# Daily report

If the `simple-english` skill is available, follow it for everything you write for the user.

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

The report is a fixed format: one heading, one table, one `Skipped:` line. The
user reads it in more than one place - a plain agent session in any directory,
or a supervisor session whose own instructions add a way to address the user
or words to avoid - and wants the same report in each. So the bundled script
draws the table, and your job is the one part that needs judgment: turning
session transcripts into short rows.

Everything here is read-only. The script only reads transcripts, notes and
GitHub, and you must not change any of them either: a report that edits what
it reports on cannot be trusted.

## 1. Collect

Run the collector and keep its output in a temp file. `<skill-dir>` is the
directory that holds this `SKILL.md`.

```sh
tmp=$(mktemp -d)
python3 <skill-dir>/scripts/daily_report.py collect > "$tmp/collected.json"
```

"Today" is the local day, midnight to midnight. For another day, add
`--date YYYY-MM-DD` (for "yesterday", work out the date first).

It reads:

| Source | Where |
|---|---|
| Claude sessions | `$CLAUDE_CONFIG_DIR/projects` or `~/.claude/projects` |
| Codex sessions | `$CODEX_HOME/sessions` and `archived_sessions`, or under `~/.codex` |
| Notes vault | `$AGENT_NOTES_DIR`, or the `--vault` path |
| GitHub | the GitHub CLI (`gh`), as the logged-in user |

Each source in the JSON has a `status`: `ok`, `empty` or `unavailable`, with a
`reason` when it is not `ok`. The script turns these into the `Skipped:` line
by itself, so a missing source is reported, never silently dropped.

If the notes source says `needs_vault_path`, `$AGENT_NOTES_DIR` is unset. Ask
the user for the vault path and run `collect` again with `--vault <path>`. Do
not guess a path: a wrong vault gives a wrong report that looks right. If the
user cannot answer (for example a non-interactive run), go on, and the notes
vault shows as skipped.

## 2. Write the session rows

The script renders GitHub and notes rows by itself. Session transcripts need
reading, so you write those rows. Read `sources.claude.items` and
`sources.codex.items`. Each session has its `project`, `title`, `branches`,
its `prompts` from today (clipped) and its `last_replies`.

Write `$tmp/rows.json`, a JSON list:

```json
[
  {"project": "ervis-skills", "what": "Fixed npm install so it ships the 4 QRSPI agents", "source": "Claude session"}
]
```

- One row per distinct piece of work in a project, not one per session. A task
  often spans several sessions: the session that did it, the review or
  validation runs on its branch, the supervisor session that dispatched it.
  Merge them into one row. Two unrelated tasks in the same project are two
  rows.
- `what` says what got done, in the past tense and under about 70 characters,
  for example "Added the daily-report skill". Take it from the title, the prompts
  and the last replies. It is a summary: never paste prompt or transcript text,
  and leave out secrets, tokens and private details.
- `project` is the session's `project` value, copied exactly, so rows group
  with the GitHub rows of the same repo. When `project_known` is false, the
  working directory is gone or was not a repo, so the name may be a worktree
  ID or a temp folder. Use the real project if the prompts, branch or other
  rows show it. Otherwise keep the given name.
- `source` is `Claude session` or `Codex session`, matching the session's
  `tool`.
- Leave out sessions with no real work: the session that is running this
  report, a one-off probe in a temp directory, and a session that only ran
  housekeeping commands such as `/clear`.

If no session has real work, write `[]`.

## 3. Render and reply

```sh
python3 <skill-dir>/scripts/daily_report.py render "$tmp/collected.json" "$tmp/rows.json"
```

Your whole reply is the rendered output, copied exactly as markdown (not in a
code block). Add nothing before or after it: no greeting, no form of address,
no summary, no offer of next steps. Do not reword anything inside it either,
even when the session's own instructions say to address the user in a certain
way or to replace certain terms. Those instructions are for conversation; the
report is a document that must read the same wherever it was made.

The rendered report looks like this:

```markdown
# Daily report - Fri 2 Oct 2026

| Project      | What                                             | Source         | Link                                         |
|--------------|--------------------------------------------------|----------------|----------------------------------------------|
| ervis-skills | Fixed npm install so it ships the 4 QRSPI agents | Claude session | -                                            |
| ervis-skills | Opened PR #12 "install QRSPI agents with npm"    | GitHub         | https://github.com/ervis/skills/pull/12      |
| firstmate    | Reviewed PR #6337 "Fix lane wake-ups"            | GitHub         | https://github.com/ervis/firstmate/pull/6337 |
| -            | Created note "qrspi-lite agents"                 | Notes vault    | [[qrspi-lite agents]]                        |

Skipped: Codex sessions (none found today)
```

Rows sort by project, with rows that have no project (`-`, usually notes)
last. GitHub rows link the full URL, notes link with a `[[wikilink]]`, and
session rows show `-`.

If `render` exits with an error about a row, fix `rows.json` and run it again.

The report goes in the chat only. Write it to a file only when the user asks
for that, and then write the same rendered text.
