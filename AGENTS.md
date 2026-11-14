# Working on this repo

This repo holds agent skills. Each one lives at
`skills/<bucket>/<skill-name>/SKILL.md`.

## Language

**Skill**:
A directory containing a `SKILL.md` with `name` + `description` frontmatter.
The unit of installation and the unit of addressing.

**Bucket**:
A grouping directory under `skills/` (`engineering/`, ...). Organisational only:
it never appears in how a skill is addressed.

A **Bucket** groups **Skills** on disk and nowhere else.

Terms that belong to one skill (`ticket`, `ready`, and so on for
`ticket-grooming`) are defined inside that skill, where the reader who needs
them already is. Promote a term up here only once a second skill starts using it.

**Draft bucket**:
`skills/draft/` holds unfinished imports. It is skipped by `check-skills.sh`,
`list-skills.sh`, `link-skills.sh`, the installer, and the npm `files` list, so
many of its skills lack `name` frontmatter (`ruby-debug` has none at all) and
that is expected. To graduate one: move it to a real bucket, fix its
frontmatter (`name` matching the directory, plus `description`), and run
`./scripts/check-skills.sh`. A real bucket is picked up by the scripts and the
package with no manifest entry.

**Settings file**:
`~/.config/ervis-skills/settings.toml`, the `.bashrc` of the skills: the place
for paths and personal values, so skills do not hard-code them. Every skill
reads it at init. Its `[paths]` keys are the **roots**, and in each root a
skill writes only in the subfolder with its own name (`<paths.data>/<skill>/`),
which it creates when it needs it. The example file in
`skills/productivity/setup/SKILL.md` is the source of truth for the keys; to
add a root, add a key there. Some skills still use older mechanisms, such as
`$AGENT_NOTES_DIR`.

**Agent**:
A Claude Code subagent at `agents/<name>/AGENT.md`, next to `skills/`.
`link-skills.sh` links each one into `~/.claude/agents/<name>.md`.
The npm package ships and installs only the agents listed as `agents/<name>/`
in `files` in `package.json`; to publish another, add its entry there. A
published agent needs `name` frontmatter matching its directory, or Claude
Code ignores it; `check-skills.sh` checks this.

## Runtime neutrality

The rules below apply to skills. Agents are Claude Code only, so they may use
Claude Code tool names and frontmatter (`tools`, `model`).

These skills have to run on Claude Code, Codex, and other harnesses. That
constrains how they are written:

- Never name a harness-specific tool as though it is guaranteed to exist.
  Describe the capability needed ("whatever can fetch a URL in this session")
  and let the agent find it. A skill that hard-codes a tool name silently
  degrades on every other runtime.
- No Claude-Code-only frontmatter fields. `name` and `description` only.
- Scripts a skill bundles should be POSIX shell or Python, not anything that
  assumes a particular agent environment.

## Adding a skill

1. Create `skills/<bucket>/<name>/SKILL.md` with `name` and `description`
   frontmatter. The `name` must match the directory exactly - harnesses key off
   the directory, so a mismatch installs it under a name nobody expects.
2. Right under the skill's title, add: "If the `simple-english` skill is
   available, follow it for everything you write for the user." Skip it only
   for a skill that sets its own output style, such as `caveman`.
3. After that line, add `INIT_LINE` from `scripts/check-skills.sh`, word for
   word. Every skill has it, also `caveman`. A skill that cannot work without
   the settings file says so where it uses a value, and tells the user to run
   `setup`.
4. Run `./scripts/check-skills.sh`.

The npm package (`@ervis/skills`) ships the whole `skills/` tree except
`deprecated/`, `in-progress/` and `draft/`, so a new skill needs no manifest entry. Skill
names must be unique across buckets: the installer refuses duplicates.

## Implementer template

`skills/engineering/implement-ruby/template.md` is a template for implementer
agents: agents that take a finished design and write code in the house style.
It is groundwork for a Senior Ruby Engineer agent and an `/implement-ruby`
skill, neither of which exists yet, so `implement-ruby/` has no `SKILL.md`.

## Writing descriptions

The `description` is the only thing an agent sees when deciding whether to load
the skill, so it carries the entire triggering burden. Include both what the
skill does and the situations it should fire in, including the phrasings a user
would actually type. Agents tend to under-trigger skills, so lean toward being
explicit about when to use it rather than terse.

## Writing the body

Explain why, not just what. These skills are read by capable models that do
better work when they understand the intent behind an instruction than when
handed a rule to follow. Heavy-handed ALL-CAPS MUSTs are a sign something needs
reframing.

Keep `SKILL.md` under ~500 lines. Past that, split detail into `references/`
and point at it from the body.

## The three rules of code change

Think and question freely. When you change code:

1. **Goal**: only what I agreed to. This file counts; a ticket says what, not how.
2. **Transparency**: each change cites its reason - our agreement, or why beyond.
3. **Done**: only code a failing check demands; pass it by meeting the goal.

A check proves the goal and can fail alone - a test, a type, an eval.
Never weaken one to pass it. A "how" others depend on is design: get my OK.
Park ideas for the end. Ask only when blocked.

## Versioning and publishing

`package.json` carries the version. Do not hand-edit `CHANGELOG.md`. The
maintainer publishes to npm with `./scripts/release.sh`; agents never run
`npm publish` or `npm login`. The README has the full Publish steps.
