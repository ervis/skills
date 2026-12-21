# The Claude Code session log

What the reader in `scripts/session_time.py` relies on. Everything here was checked on about 90 real logs, from versions 2.1.280 to 2.1.354. The format is not documented and can change: when a number looks wrong, check these facts first on a new log.

## Files

- A session is `<projects>/<project>/<session id>.jsonl`. `<projects>` is `~/.claude/projects`, or `$CLAUDE_CONFIG_DIR/projects`. `<project>` is the path of the project with each character that is not a letter or a digit changed to `-`.
- Its sub-agents are in `<session id>/subagents/**/agent-<id>.jsonl`. Next to each one, `agent-<id>.meta.json` has `description`, `agentType`, `spawnDepth`, and `toolUseId`: the tool call that started it.
- One JSON object per line. The lines are not always in the order of their timestamps.

## Rows that carry time

| Row | Meaning | How it was checked |
|---|---|---|
| `assistant` | One block of a response. `timestamp` is the **end** of the block. Rows with the same `requestId` are one response. | The next two fields fit between block ends |
| `thinkingDurationMs`, `toolInputStreamMs` | The time to stream this block, up to its `timestamp` | Equal to the time since the block before it in the same response, within 21 ms, in 2385 blocks |
| `api-request` | A request was sent. `id` matches `requestRef` of the response. | No response starts before its request, in 4492 responses |
| `call-started` | A tool started. Main agent only, from about 2.1.350. | Usually 0 to 0.1 s after the response ends, also when the block ended long before |
| `user` with `tool_result` | A tool ended | The runtime in the result of web tools is a little shorter than the time to this row |
| `user` with `origin.kind` | A prompt: `human`, `task-notification` (background work), or `peer` (another agent) | |
| `user` with `isMeta` and no origin, or `isCompactSummary` | Text from the harness. Nobody waited for it. | |
| `user` with `interruptedMessageId` | The user stopped the response | |
| `system` `compact_boundary` | The end of a compaction, with `compactMetadata.durationMs` | |

Traps:

- An `api-request` with no response has two causes. When an interruption follows, the model worked until then. When a prompt with the same `parentUuid` follows, the user took the prompt back before any output, and the log does not say when.
- Claude Code compacts a session that stays idle, about 54 minutes after the last turn. That is not the end of a wait, and not a part of the session when nothing comes after it.
- The first row of a sub-agent can be an attachment that was copied from the parent, with an older timestamp. The lane starts at the first prompt or work.
- An `Agent` call in the background returns in milliseconds. The work is in the log of the sub-agent.
- `permissionDecision.source` starts with `user` when a person decided. Versions 2.1.280 and 2.1.283 have no such field, and no `call-started`.

## Two independent checks

The log also has numbers from the harness itself. The script does not use them, so they can test it:

- `system` `turn_duration`: the sum of `durationMs` is the working time of a session with no sub-agents, interruptions, or questions. The script was within 1% in 11 of 12 sessions, and 2.1% in the other.
- `cost-state`: `totalAPIDuration` and `totalToolDuration`, in the last such row. The model time of the script was usually 1% to 10% lower, because the harness also counts its own small requests, such as titles. Tool time matches within seconds in newer logs. In older logs the script is higher, because approvals are in it.

## Another log format

`read_claude_code(path)` is the only code that knows this format. A reader for another agent returns the same `Session`: a list of `Lane`s, the main agent first, each with

- `Span`s: work with a start and an end in ms, of the kind `model` or `tool`, a category, the step (the response) that it belongs to, and an activity for a tool, and
- `Mark`s: the points where a prompt or an interruption came in, with the category of the gap before them.

The attribution, the summary, and the report then work with no change. The selection of files (`find_session`, `project_folder`) also needs a branch, because it follows the folders of Claude Code.
