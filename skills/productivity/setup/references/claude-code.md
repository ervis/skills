# Setup in Claude Code

## The rule

Write the file `~/.claude/rules/ezskills.md` with the rule from `SKILL.md`, word for word, and nothing else. Claude Code loads each `.md` file in `~/.claude/rules/` into every new session. If the file exists with a different text, replace the whole file.

Do not put the rule in `~/.claude/CLAUDE.md`. That file belongs to the user.

Source: https://code.claude.com/docs/en/memory.md

## Write access

Change the user settings file `~/.claude/settings.json`. These settings apply in every project. If the file is a symbolic link, change the file that it points to.

Add two entries for each owned root:

- In `permissions.allow`, an `Edit` rule. For a root in the home folder, write `Edit(~/<path under home>/**)`. For another root, write `Edit(//<absolute path>/**)`. A single leading `/` means a path in the project, so it does not work here.
- In `sandbox.filesystem.allowWrite`, the path of the root, as it is in the init file. Sandbox paths accept `~` for the home folder, so the entry works on Linux and macOS. It lets shell commands write in the root when the Bash sandbox is on. Add it also when the sandbox is off. Do not change `sandbox.enabled`.

For example, for the default owned roots:

```json
{
  "permissions": {
    "allow": [
      "Edit(~/.ezskills/data/**)",
      "Edit(~/.ezskills/state/**)",
      "Edit(~/.ezskills/cache/**)"
    ]
  },
  "sandbox": {
    "filesystem": {
      "allowWrite": ["~/.ezskills/data", "~/.ezskills/state", "~/.ezskills/cache"]
    }
  }
}
```

After the change, make sure that the file is still valid JSON, for example with `python3 -m json.tool ~/.claude/settings.json > /dev/null`.

Sources: https://code.claude.com/docs/en/permissions.md, https://code.claude.com/docs/en/sandboxing.md (sandbox paths: "`~/.kube` is relative to your home directory")
