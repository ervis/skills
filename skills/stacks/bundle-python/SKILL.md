---
name: bundle-python
description: The Python bundle of providers - exact code navigation through a language server (pyright or basedpyright) that sees the project's environment, and running one test file with pytest - with what each provider misses. Load it when inspect-stack lists bundle-python as enabled for the project, or when a task in a Python project needs exact navigation ("who calls this", "find references", "go to definition", "what implements this", "call hierarchy") or needs to run a Python test, and another skill asks for the code-navigation or run-tests capability.
---

# Bundle: Python

If the `simple-english` skill is available, follow it for everything you write for the user.

This is a bundle: the providers that a Python project needs, loaded together. It holds no promise of its own. Other skills name a capability; inspect-stack binds it to a provider of this bundle when the user enabled the bundle and its checks passed. `bundle.toml` declares the signals, the asks, and the checks.

## Providers

| Capability | Provider | Exactness | How |
|---|---|---|---|
| code navigation | python-language-server: the session's language-server tool, with pyright or basedpyright | exact | [references/code-navigation-language-server.md](references/code-navigation-language-server.md) |
| run tests | pytest, in the project's environment | exact | [references/run-tests-pytest.md](references/run-tests-pytest.md) |

Each provider file says what the provider misses. The fallback for code navigation is the text-search provider of `bundle-text-search`.

## What exact navigation needs

A language server is exact only when it resolves the project's imports. Without the project's environment, it still starts and answers, and it follows the project's own code, but names from dependencies do not resolve: a call through a type that comes from a dependency gives no result, and an empty result then looks like "no callers". So the navigation check of the doctor needs four things in this order:

1. **pyright**, available to the session's language-server tool.
2. **An environment with the project's dependencies**, at a path that the user gives.
3. **pyright uses that environment:** the session started with the environment active, or the project's pyright config names it (`venvPath` and `venv`). A change needs a new session, so that the language server starts again.
4. **Navigation works, with the environment:** incoming calls on a probe method list its known caller, and the definition of a third-party import lands in the environment. The agent runs this check, as the provider file says.

When a check fails, the agent quotes the project's own setup steps, found with the `doc_terms` of each ask in `bundle.toml`.

## The probe

The navigation check has two parts, because each one alone can pass when the other fails:

- **A call through a type:** a method that the project calls through an attribute whose type comes from another module, with one caller that text search can see. This shows that the language server follows the project's own code. It does not show that the environment is used: a type that the project annotates resolves without it.
- **A third-party import:** the definition of a name that the project imports from a dependency. It lands in the environment only when the language server uses the environment.

Pick both once for each project, and record them as the value `probe` (`resolve.py answer --bundle bundle-python --ask probe --value "<file:line> <method> <- <file:line> <caller>; import <file:line> <name>"`), so that each later check uses the same probe.

For example, in Apache Superset: `superset/extensions/ssh.py:209 SSHManager.create_tunnel <- superset/models/core.py:614 Database.get_sqla_engine; import superset/extensions/ssh.py:27 Flask`. The caller reaches the method through `ssh_manager_factory.instance`, a property typed `SSHManager`. In a session in the project with no environment, part A passes and part B finds no definition. With the environment active, B lands in `site-packages/flask/app.py`.
