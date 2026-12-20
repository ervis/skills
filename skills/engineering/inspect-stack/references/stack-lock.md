# stack.lock and the layers

## Where the state is

Like a lockfile, `stack.lock` writes down the outcome of a resolution, so that the next session reuses it. It belongs to one machine, so it is outside the project by default:

```
<inspect-stack.projects>/            ~/.ezskills/projects by default; $EZSKILLS_PROJECTS overrides it
  <key>/                             github.com-apache-superset: from the git remote origin, else from the path
    stack.lock                       the project-local layer, the health checks, and the last resolution
    sessions/<session id>.json       the session layer; removed after a week
```

The home layer is `<inspect-stack.pins>`, or `<data>/inspect-stack/pins.json`. The project layer is the team's `.ezskills/stack.toml`, in the project. `resolve.py where` prints each path.

## The layers

A later layer wins, for each bundle, each capability, and each value:

1. **home:** the user's choices for each project, such as "never suggest bundle-x".
2. **project:** the team's committed file. The resolver only reads it.
3. **project-local:** this machine's choices for this project, in `stack.lock`. The default for `decide` and `answer`.
4. **session:** this session's choices, and the providers that the user named in a prompt.
5. **the prompt:** a provider that the user names now, passed as `--pin`.

The same goes for zsh (`~/.zprofile` at login, then `~/.zshrc` for each shell) and for direnv: the closer layer wins.

## The form of stack.lock

JSON, written only by the resolver. `ezskills-stack-lock/1`:

```json
{
  "format": "ezskills-stack-lock/1",
  "project": {"key": "github.com-apache-superset", "key_source": "git remote origin"},
  "decisions": {
    "bundles": {"bundle-python": {"choice": "enable", "at": "2026-12-20T01:00:00+00:00"},
                "bundle-x": {"choice": "decline", "at": "...", "signals": ["the evidence when it was declined"]}},
    "providers": {"code-navigation": "python-language-server"},
    "values": {"bundle-python": {"venv": "/abs/path/to/venv", "probe": "superset/extensions/ssh.py:209 ..."}},
    "docs": {"bundle-python": {"environment": {"path": "docs/.../development-setup.md", "line": 453, "quote": "..."}}}
  },
  "health": {
    "bundle-python": {
      "at": "...", "root": "/abs/checkout", "quick": false, "values": {"venv": "..."},
      "checks": [{"id": "deps", "name": "...", "status": "ok", "detail": "...", "at": "...", "seconds": 1.2},
                 {"id": "navigation", "by": "agent", "status": "ok", "detail": "incomingCalls on ... found ..."}],
      "can": {"navigate-exactly": {"value": true, "check": "navigation", "at": "...", "why": null},
              "run-tests": {"value": false, "check": "tests", "why": "failed: ..."}}
    }
  },
  "resolution": { "...": "below" }
}
```

A declined bundle keeps the evidence of its signals. It is suggested again only when that evidence changes, such as a new signal file.

## The form of the resolution

`ezskills-stack-resolution/1`. The resolver writes it under `resolution`, and prints it with `resolve --format json`:

| Field | What it holds |
|---|---|
| `project` | the root, the key and where it came from, and the commit |
| `fingerprint` | the sha256 of the inputs, and the inputs: each signal file's hash (or `absent`), each glob's matches, each tool's path, each declaration's hash, each layer's hash, and the health's hash. The same fingerprint means a fresh lock: the resolver reuses it. |
| `layers` | each layer, its path, and whether it set anything |
| `registry` | the folders searched, and each bundle found |
| `signals` | for each bundle: held or not, and the evidence |
| `enabled` | each enabled bundle: who enabled it (a layer, or "required by"), its `SKILL.md`, its values, its open asks, and its last health check |
| `capabilities` | for each capability of an enabled bundle: the chosen provider, its exactness, its provider file, why it was chosen, what it covers and misses, `degraded` when a more exact one is not usable, and each candidate with its status (`usable`, `missing-tool`, `not-checked`, `check-failed`, ...) and the reason |
| `can` | what the environment can do, from the last doctor run in this checkout |
| `suggestions` | each bundle whose signals hold, with no standing decision: the evidence, its providers, and what it would ask |
| `declined` | each bundle that is not suggested again, and the layer that says so |
| `missing_tools` | each tool that a provider of an enabled bundle needs and does not find |
| `warnings` | each problem: a declaration that does not parse, a pin to a provider that is not usable, a bundle that is enabled but whose signals no longer hold |

A change to these forms only adds fields. A change that removes or renames one gets a new format version.
