---
name: setup
description: Set up ezskills - ask the user for the global settings, write them to the init file `~/.ezskills/config/init.md`, add a rule that makes every session read that file, create the folders that it names, and give the agent write access to the folders that the skills own, with no permission prompts. Use when the user says "setup", "set up ezskills", or "set up the skills", or when a skill cannot write to one of its folders.
---

# Setup

If the `simple-english` skill is available, follow it for everything you write for the user.

The init file `~/.ezskills/config/init.md` holds the settings of the user for all ezskills skills. A one-line rule in the harness tells the agent to read it before it uses one of the skills. The rule points to the file and does not copy it, so a change to the file takes effect with no new run of this skill. Each skill has its own default for each setting that it uses, so the file needs only the values that the user wants.

Safe to run again.

## The home folder

All files of ezskills are in `~/.ezskills/`. Its subfolders follow the XDG Base Directory kinds, so that each kind can move to its own XDG folder later with no change to the skills:

| Folder | Kind | XDG folder for a later move |
|---|---|---|
| `config/` | The init file. The user edits it and can keep it in dotfiles. | `~/.config/ezskills/` |
| `data/` | Files that the skills keep and can make again. | `~/.local/share/ezskills/` |
| `state/` | Files that belong to this machine only, such as history and logs. | `~/.local/state/ezskills/` |
| `cache/` | Files that are safe to delete at any time. | `~/.cache/ezskills/` |

## The init file

```markdown
# ezskills init

Settings for the ezskills skills. Change them at any time.
A skill uses its own default for a setting that is not here.

## global

- data: ~/.ezskills/data
- state: ~/.ezskills/state
- cache: ~/.ezskills/cache
- vault: ~/vaults/ervis
- worktrees: ~/wt

## models

The model for the subagents that a skill starts, one line for each skill:
`- <skill>: <model>`. A skill with no line here uses the model of the session.
```

`## global` holds the **roots**: folders that the skills share. In each root, a skill writes only in the subfolder with its own name, for example `<data>/<skill>/`. A skill uses a root only through its key, such as `<data>`, and never through a fixed path.

Logs are the exception, because a log belongs to one run and not to one skill. A run writes its logs in `<state>/logs/<time>_<agent>_<session id>/`, for example `<state>/logs/2026-11-28T10-15_claude_<session id>/`. The time comes first, so the folders sort in time order. The first run that writes a log creates the folder.

- `data`, `state`, `cache`: the folders that the skills own, of the kinds in the table above.
- `vault`: the notes vault of the user, for results that the user keeps and reads.
- `worktrees`: the git worktrees that skills open.

`## skills` holds the settings of a single skill, in a `### <skill>` section of `- key: value` lines. A skill refers to a setting as `<skill.key>`, and gives its default where it uses it. The example has no `## skills` section. Do not add one: the user adds it when a skill has a setting.

`## models` maps a skill to a model, in `- <skill>: <model>` lines. For example:

```markdown
- qrspi-lite-research: sonnet
- qrspi-lite-design: opus high
```

- `<skill>` is the name of the skill, as in its frontmatter.
- `<model>` is a model name that the harness accepts, such as `sonnet` or `opus` in Claude Code. An effort level can follow the name, such as `opus high`.
- The model applies to the subagents that the skill starts. The session itself stays on its model, because a skill cannot change the model of a session that runs.
- A skill with no line uses the model of the session: its subagents get no model, so they inherit it. The same applies when the section is missing, and when the harness cannot give a model to a subagent.
- The line of the user is stronger than a model that the skill names in its own text.

The example has the section with no lines, so each skill uses the model of the session until the user adds a line. The two sentences below the heading are part of the init file: they tell the agent what to do with the lines, so no skill has to say it again.

Paths start with `~`, so the same file works on each operating system. Where a config file needs an absolute path, expand `~` to the home folder of the user.

## The rule

```markdown
Before you use any ezskills skill, read `~/.ezskills/config/init.md` in full, unless you read it already in this session. It has the user's settings for those skills.
```

## 1. Write the init file

Ask the user for the `## global` values. If the session has a tool for questions with options, use it. Otherwise ask in plain text.

1. Show each `## global` key with its value: the value in the init file if the file exists, else the default from the example. Then ask one question, with the options "Use these values" and "Change some".
2. If the user picks "Change some", ask for each key in turn. Offer the shown value as the first option, so that the user can keep it, and let the user type a new path. A path starts with `~/` or `/`. A path that does not exist is correct: step 1 creates it.

Then write the init file. If it does not exist, write it from the example, with the values of the user. If it exists, change only the `## global` lines that the user changed, and keep all other content. The file belongs to the user.

If the file has no `## models` section, add the section from the example at the end of the file, with no lines. Do not ask the user for models, and do not change a line that is there. Tell the user that a `- <skill>: <model>` line in that section sets the model of a skill, and that a skill with no line uses the model of the session.

Then create each root that does not exist, also when no skill has files there yet. Do not change a root that exists: it can hold files of the user.

Done when the init file has the values of the user and a `## models` section, and each root exists.

## 2. Add the rule and the write access

Find the harness that you run in. Then follow its reference file:

- Claude Code: [references/claude-code.md](references/claude-code.md)
- Codex: [references/codex.md](references/codex.md)

Each reference file says where the rule goes and how to give the agent write access to the **owned roots**: `data`, `state`, and `cache`. The other roots belong to the user, so the agent asks before it writes there. Each reference file changes config files of the user. Read each file first, keep all its other content, and change only the parts that the reference file names.

Ask the user before you do a change that the reference files do not cover: a different harness (find in its docs which file it loads into every session, and how to let the agent write to a folder outside the project), or removal of the entries for an owned root that the user moved.

Done when the harness has the rule, word for word, and its config lets the agent write to each owned root with no prompt.

## 3. Check

Write the file `.setup-check` in each owned root with the file-write capability of this session. Then, in one shell command with absolute paths, write and delete `.setup-check` in each owned root again.

Done when all writes succeed with no permission prompt. If a prompt still shows, tell the user to start a new session and run the check again. Some harnesses read their config only at the start of a session.

## 4. Report

Tell the user:

- the path of the init file, and each root,
- where you added the rule, and the config lines that you added,
- the result of the check,
- that the rule loads in new sessions, so start a new one.
