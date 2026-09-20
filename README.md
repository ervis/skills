# Ervis Zyka's Skills

Agent skills I use for real engineering work. Runtime-neutral: plain `SKILL.md`
files with no harness-specific tool names, so they work on Claude Code, Codex,
and anything else that speaks Agent Skills.

## Skills

| Skill | What it does |
|---|---|
| [`ticket-grooming`](./skills/engineering/ticket-grooming) | Challenges a ticket until a coding agent could build it with zero open questions. Verifies the ticket's claims against the real code, then writes ranked blocking questions plus a rewritten dev-ready ticket. |

## Install

Pick one door. Installing both leaves you with every skill twice.

<details>
<summary><strong>Claude Code plugin</strong> - managed, updates when I ship</summary>

```bash
/plugin marketplace add ervis/skills
/plugin install ervis@ervis
```

Skills then show up prefixed, e.g. `ervis:ticket-grooming`.

</details>

<details>
<summary><strong>Codex and other agents</strong> - editable copies you own</summary>

```bash
npx skills@latest add ervis/skills
```

Writes the skills into your repo as ordinary files. Nothing updates behind your
back; pull later changes with `npx skills update`.

</details>

<details>
<summary><strong>Local dev</strong> - symlinks, for working on this repo</summary>

```bash
./scripts/link-skills.sh
```

Symlinks every skill into `~/.claude/skills` and `~/.agents/skills`. Because
they are links and not copies, `git pull` is all it takes to stay current.

</details>

## Layout

```
skills/<bucket>/<skill-name>/SKILL.md
```

The bucket (`engineering/`, ...) is for humans reading the repo. It does not
appear anywhere in how a skill is addressed: the name comes from the skill's
own directory, and the prefix comes from the plugin name in
`.claude-plugin/plugin.json`.

## Working on the skills

```bash
./scripts/list-skills.sh    # every SKILL.md in the repo
./scripts/check-skills.sh   # frontmatter, name/dir match, manifest in sync
./scripts/link-skills.sh    # install locally as symlinks
```

Run `check-skills.sh` before pushing. It catches the failures that are silent
and annoying to debug later: a skill whose frontmatter `name` drifted from its
directory, a new skill missing from `plugin.json` (so it never installs), and a
stale manifest path (which breaks plugin install for everyone).

## Licence

MIT
