# Write access in Codex

Change the user config file `~/.codex/config.toml`.

Add the absolute path of each root to `writable_roots` in the `[sandbox_workspace_write]` table. The docs do not say that `~` works here. For example:

```toml
[sandbox_workspace_write]
writable_roots = ["/home/<user>/.local/share/ervis-skills"]
```

If the table exists, add the paths to it. TOML does not allow a second table with the same name.

The table applies only when `sandbox_mode = "workspace-write"`. If the mode is different, tell the user, and do not change the mode.

If the file uses `default_permissions` (named permission profiles), do not add the table, because the docs say not to mix the two. Tell the user, and add the roots to the profile that is in use.

Source: https://developers.openai.com/codex/config-reference
