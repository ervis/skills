# Write access in Claude Code

Change the user settings file `~/.claude/settings.json`. These settings apply in every project.

Add two entries for each root:

- In `permissions.allow`, an `Edit` rule. For a root in the home folder, write `Edit(~/<path under home>/**)`. For another root, write `Edit(//<absolute path>/**)`. A single leading `/` means a path in the project, so it does not work here.
- In `sandbox.filesystem.allowWrite`, the absolute path of the root. It lets shell commands write in the root when the Bash sandbox is on. Add it also when the sandbox is off. Do not change `sandbox.enabled`.

For example, for the root `/home/<user>/.local/share/ervis-skills`:

```json
{
  "permissions": { "allow": ["Edit(~/.local/share/ervis-skills/**)"] },
  "sandbox": { "filesystem": { "allowWrite": ["/home/<user>/.local/share/ervis-skills"] } }
}
```

After the change, make sure that the file is still valid JSON, for example with `python3 -m json.tool ~/.claude/settings.json > /dev/null`.

Sources: https://code.claude.com/docs/en/permissions.md, https://code.claude.com/docs/en/sandboxing.md
