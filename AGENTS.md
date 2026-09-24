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

## Runtime neutrality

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
2. Run `./scripts/check-skills.sh`.

The npm package (`@ervis/skills`) ships the whole `skills/` tree except
`deprecated/` and `in-progress/`, so a new skill needs no manifest entry. Skill
names must be unique across buckets: the installer refuses duplicates.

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

## Versioning and publishing

`package.json` carries the version. Do not hand-edit `CHANGELOG.md`. The
maintainer publishes to npm with `./scripts/release.sh`; agents never run
`npm publish` or `npm login`. The README has the full Publish steps.
