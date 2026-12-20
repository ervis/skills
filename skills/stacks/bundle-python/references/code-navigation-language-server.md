# Provider: code navigation with a Python language server

Provides: code navigation. Exactness: exact, for code that the language server can resolve.

Applies when: `pyright-langserver` or `basedpyright-langserver` is installed, the session has a tool that talks to it, and the doctor's checks `venv`, `deps`, `language-server`, `pyright-venv`, and `navigation` passed in this checkout.

## The tool

In Claude Code, the built-in LSP tool, with the `pyright-lsp@claude-plugins-official` plugin enabled and pyright on the PATH. The language server starts in the session's project folder, with the session's environment. In another harness, use its language-server tool, if it has one. When the session has none, this provider is not usable: use the text-search provider, and say so.

| To find | LSP tool operation |
|---|---|
| where a name is defined | `goToDefinition` |
| each reference to a symbol, with its definition | `findReferences` |
| the callers of a function or method | `incomingCalls` (it prepares the call hierarchy for you) |
| what a function calls | `outgoingCalls` |
| implementations and overrides | `goToImplementation`; for subclasses, `findReferences` on the class |
| a symbol by name | `workspaceSymbol` with a query |
| the type of an expression | `hover` |

Positions are 1-based: the line, and the character of the symbol's name. Put the position on the name, such as the `c` of `def create_tunnel`, not on `def`.

## What it misses

- Names built at run time: `getattr`, `importlib`, string dispatch, plugin registries. Search for them as text.
- An attribute whose type it cannot infer, such as an untyped `self._x = load_class_from_name(...)`. A typed property or annotation is followed.
- Code in other languages, templates, and SQL, and code outside the project and its environment.
- Type hierarchy: pyright has no type-hierarchy request. Use `goToImplementation`, or `findReferences` on the class.

**An empty result is not proof of no callers.**

- The first query after the language server starts can be empty while it indexes the project. Ask again, up to three times.
- The language server resolves imports from the session's project folder. For a file outside that folder, even the project's own imports do not resolve, and each query is empty.
- If the file has unresolved imports (the diagnostics say "Import ... could not be resolved"), the language server does not see the environment, and a call through a type from a dependency is not found.

In each case, record the navigation check as failed, not as "no callers", and fall back to text search with lower certainty.

## The navigation check

The doctor cannot run this check: only the agent can call the session's language-server tool.

1. Read the probe: `resolve.py asks --bundle bundle-python` shows it. If there is none, pick one, as `SKILL.md` says, and record it.
2. **A:** run `incomingCalls` on the probe method, asking again up to three times while it is empty. If the tool gives no call hierarchy, run `findReferences` instead.
3. **B:** run `goToDefinition` on the probe's third-party import.
4. The check passes only when A lists the known caller and B lands in the environment. Record it:

   ```
   resolve.py check --project <root> --bundle bundle-python --id navigation --status ok \
     --detail "A: incomingCalls on superset/extensions/ssh.py:209:9 found get_sqla_engine at superset/models/core.py:614; B: goToDefinition on ssh.py:27:19 (Flask) -> <venv>/lib/python3.12/site-packages/flask/app.py:81"
   ```

   Otherwise record `--status failed`, with what each query returned, and the unresolved imports that the diagnostics show.

The result stands until the values change, such as a new environment path. Run it again after the user changes the environment, in a new session.
