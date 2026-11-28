# Setup in Codex

## The rule

Codex loads the user file `~/.codex/AGENTS.md` into every session. Put the rule from `SKILL.md` there, word for word, between these two marker lines:

```markdown
<!-- ezskills: start -->
<rule>
<!-- ezskills: end -->
```

If the markers exist, replace only the text between them. If they do not exist, add the block at the end of the file. Keep all other content of the file: it belongs to the user. If the file does not exist, create it with only the block.

Source: https://developers.openai.com/codex/guides/agents-md

## Write access

Change the user config file `~/.codex/config.toml`.

Add the absolute path of each owned root, with `~` expanded, to `writable_roots` in the `[sandbox_workspace_write]` table. The docs do not say that `~` works here. For example, for the default owned roots:

```toml
[sandbox_workspace_write]
writable_roots = ["/home/<user>/.ezskills/data", "/home/<user>/.ezskills/state", "/home/<user>/.ezskills/cache"]
```

If the table exists, add the paths to it. TOML does not allow a second table with the same name.

The table applies only when `sandbox_mode = "workspace-write"`. If the mode is different, tell the user, and do not change the mode.

If the file uses `default_permissions` (named permission profiles), do not add the table, because the docs say not to mix the two. Tell the user, and add the owned roots to the profile that is in use.

Source: https://developers.openai.com/codex/config-reference
