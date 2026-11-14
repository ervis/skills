---
name: setup
description: Set up the skills home - the settings file `~/.config/ervis-skills/settings.toml` that every ervis-skills skill reads at init, and the folders that it names - and give the agent write access to the folders with no permission prompts. Use when the user says "setup", "set up ervis-skills", or "set up the skills home", when a skill cannot find the settings file or cannot write to its folder, or when the user changes a path in the settings file.
---

# Setup

If the `simple-english` skill is available, follow it for everything you write for the user.

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

The settings file works like a `.bashrc` for the skills of ervis-skills. Every skill reads it at init, so the skills do not hard-code paths or personal values. Its own path is the only fixed path.

## The settings file

```toml
# Read by every ervis-skills skill at init. Run the setup skill after you change [paths].

[paths]
# Settings that the user picks. This file stays in ~/.config/ervis-skills/
# even if you change this path.
config = "/home/<user>/.config/ervis-skills"
# Files that a skill makes and keeps, for example transcripts.
data = "/home/<user>/.local/share/ervis-skills"
```

Each value of `[paths]` is a **root**: an absolute path to a folder where skills keep their files, each skill in a subfolder with its name. The user can change a root, or add other sections and keys.

Safe to run again.

## 1. Write the settings file and create the roots

If the settings file does not exist, write it from the example above, with the real home folder in place of `/home/<user>`. If it exists, keep all its values and keys, and add only the keys of the example that are missing.

Then create each root.

Done when the file has each key of the example and each root exists.

## 2. Give write access

Find the harness that you run in. Then follow its reference file:

- Claude Code: [references/claude-code.md](references/claude-code.md)
- Codex: [references/codex.md](references/codex.md)

Each reference file changes a config file of the user. Read the file first, keep all its other content, and add only the entries that are missing.

Ask the user before you do a change that the reference files do not cover: config for a different harness (find in its docs how to let the agent write to a folder outside the project), or removal of the entries for a root that the user moved.

Done when the config of the harness lets the agent write to each root with no prompt.

## 3. Check

Write the file `.setup-check` in each root with the file-write capability of this session. Then, in one shell command with absolute paths, write and delete `.setup-check` in each root again.

Done when all writes succeed with no permission prompt. If a prompt still shows, tell the user to start a new session and run the check again. Some harnesses read their config only at the start of a session.

## 4. Report

Tell the user the path of the settings file, the roots, the config lines that you added, and the result of the check.
