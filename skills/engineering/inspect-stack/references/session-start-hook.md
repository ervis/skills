# The session-start hook

An optional hook runs the resolver when a session starts. It runs the quick checks of the enabled bundles (a deep check keeps its last result), and prints:

- the enabled stack: each bundle, with its last health check and a pointer to its `SKILL.md`,
- the provider of each capability, with a pointer to its provider file,
- what the environment can do,
- a note for each check that passed before and fails now,
- one line when new suggestions exist.

It prints names and pointers, never the bodies of skills, and nothing when the project has no stack. It never enables a bundle, and it never asks: the inspect-stack skill does that. It never fails the session: an error goes to stderr, and the exit code is 0.

The hook is `scripts/session-start.sh` in this skill's folder. It reads the hook's JSON (`cwd`, `session_id`) from stdin.

## Claude Code

Add this to `~/.claude/settings.json` (each project) or to a project's `.claude/settings.json`, with the path of this skill's folder. A `SessionStart` hook's output goes into the context of the session.

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "sh ~/.claude/skills/inspect-stack/scripts/session-start.sh",
            "timeout": 60
          }
        ]
      }
    ]
  }
}
```

For tests, set `EZSKILLS_PROJECTS` and `EZSKILLS_INIT` in the command, so the hook reads and writes a temporary folder.

## Other harnesses

Run the same command at session start, with `{"cwd": "<project>", "session_id": "<id>"}` on stdin, or run `python3 <skill>/scripts/resolve.py hook --project <project> --session <id>`, and put its output in the session's context. A harness that keeps metadata for each project, such as a supervisor of agents, can run it once and give the summary to each worker. Without a hook, the inspect-stack skill runs step 1 when work starts.
