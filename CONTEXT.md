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

**Ticket**:
A unit of requested work in an external tracker (JIRA at work, GitHub Issues
elsewhere). Deliberately called "ticket" rather than "issue" because the skills
here address tickets written by product, and that is the word those teams use.

**Ready**:
A ticket is ready when a competent coding agent could implement it end to end
without asking anyone a question. This is the definition `ticket-grooming`
tests against, and it is deliberately harsher than "well written".

## Relationships

- A **Plugin** exposes many **Skills**, each addressed as `<plugin name>:<skill name>`
- A **Bucket** groups **Skills** on disk and nowhere else
- `ticket-grooming` consumes a **Ticket** and judges it against **Ready**
