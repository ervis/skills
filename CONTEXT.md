# Ervis Skills

## Language

**Skill**:
A directory containing a `SKILL.md` with `name` + `description` frontmatter.
The unit of installation and the unit of addressing.

**Bucket**:
A grouping directory under `skills/` (`engineering/`, ...). Organisational only:
it never appears in how a skill is addressed.

**Plugin name**:
The `name` in `.claude-plugin/plugin.json`. Becomes the prefix on every skill
(`ervis:ticket-grooming`). Currently `ervis`.

**Marketplace name**:
The `name` in `.claude-plugin/marketplace.json`. The handle a marketplace is
added under. Currently also `ervis`, but a separate field with a separate job -
it is not the prefix.

## Relationships

- A **Plugin** exposes many **Skills**, each addressed as `<plugin name>:<skill name>`
- A **Bucket** groups **Skills** on disk and nowhere else

## Scope

This file holds vocabulary that spans the repo. Terms that belong to one skill
(`ticket`, `ready`, and so on for `ticket-grooming`) are defined inside that
skill, where the reader who needs them already is. Promote a term up here only
once a second skill starts using it - otherwise this file grows into a glossary
nobody reads.
