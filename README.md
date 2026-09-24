# Ervis Zyka's Skills

Agent skills I use day to day - engineering, productivity and research.

Runtime-neutral: plain `SKILL.md` files with no harness-specific tool names, so
they work on Claude Code, Codex, and anything else that speaks Agent Skills.

## Skills

### Engineering

| Skill | What it does |
|---|---|
| [`ticket-grooming`](./skills/engineering/ticket-grooming) | Challenges a ticket until a coding agent could build it with zero open questions. Verifies the ticket's claims against the real code, then writes ranked blocking questions plus a rewritten dev-ready ticket. |

### Productivity

Nothing here yet.

### Research

Nothing here yet.

## Install

Pick one door. Installing both leaves you with every skill twice.

<details open>
<summary><strong>npm</strong> - one command on a new laptop, needs only Node</summary>

```bash
npx @ervis/skills@latest
```

Copies every skill into `~/.claude/skills` (Claude Code) and `~/.agents/skills`
(Codex and other agents). Run it again any time to update.

</details>

<details>
<summary><strong>npx skills</strong> - installs straight from GitHub, for Claude Code, Codex and other agents</summary>

`npx skills` clones `github.com/ervis/skills`, so it only works while you can
read that repo. While it is private you need to be signed in (`gh auth login`,
or an SSH key on your GitHub account); anonymous installs fail with a clone
error.

```bash
npx skills@latest add ervis/skills
```

Pick the skills and agents interactively, or skip the prompts:

```bash
npx skills@latest add ervis/skills --list                       # see what is available
npx skills@latest add ervis/skills -s ticket-grooming -a codex  # one skill, one agent
npx skills@latest add ervis/skills -s '*' -a '*' -g -y          # everything, everywhere, user-level
```

Without `-g` the skills are copied into the current project (for Claude Code,
`./.claude/skills/ticket-grooming`); with `-g` they go into your home directory.
Nothing updates behind your back; pull later changes with `npx skills update`.

</details>

<details>
<summary><strong>Installer flags</strong> - dry run, custom target, forcing</summary>

`npx @ervis/skills` (the `ervis-skills` bin) copies the skills into
`~/.claude/skills` and `~/.agents/skills`.

```bash
npx @ervis/skills --dry-run           # show what would change, touch nothing
npx @ervis/skills --target ./skills   # install somewhere else (repeatable)
npx @ervis/skills --force             # also replace skills it did not install
```

Each copy it makes carries a `.ervis-skills` marker. Re-running updates those
copies in place and leaves anything else alone (your own skills, or symlinks from
the local dev path) unless you pass `--force`. Use `@latest` to pick up a new
release.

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

Buckets are `engineering/`, `productivity/` and `research/` - see
[`skills/README.md`](./skills/README.md) for what belongs where. They are for
humans reading the repo and appear nowhere in how a skill is addressed: the
skill name comes from its own directory.

## Working on the skills

```bash
./scripts/list-skills.sh    # every SKILL.md in the repo
./scripts/check-skills.sh   # frontmatter and name/dir match
./scripts/link-skills.sh    # install locally as symlinks
```

Run `check-skills.sh` before pushing. It catches the failures that are silent
and annoying to debug later: a skill whose frontmatter `name` drifted from its
directory, or a skill with missing frontmatter.

### Publishing to npm

The package is `@ervis/skills` (public, scoped to the `ervis` npm user). It ships
only `skills/` and `bin/install.js`. To release:

Publishing makes every shipped skill world-readable on the public npm registry,
even while the GitHub repo is private. `npm publish` is not easily undone
(unpublishing is restricted and a published version number can never be reused),
so check what `npm pack --dry-run` lists before releasing.

```bash
npm login                      # once
# bump "version" in package.json - npm refuses to republish a version
./scripts/release.sh --dry-run # check-skills.sh + npm pack --dry-run, nothing published
./scripts/release.sh           # same, then asks before npm publish
```

To try the installer without publishing, pack it and run the tarball in a
throwaway home: `npm pack`, then
`HOME=$(mktemp -d) npx ./ervis-skills-<version>.tgz`.

## Licence

MIT
