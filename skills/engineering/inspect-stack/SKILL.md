---
name: inspect-stack
description: Finds the stack of a project (the languages, frameworks, databases, and tools that it uses) from a few signal files, suggests the matching bundles of providers, enables only the ones that the user agrees to, interviews the user for the tools that each bundle needs, runs a doctor that checks what the agent really has (a language server that resolves the project's imports, tests that run), and records it in the project's stack.lock, so that later sessions and other skills load the right providers without asking again. Use it when the user says "inspect the stack", "what stack is this", "set up this project for you", "enable python", "doctor", "health check", "can you navigate this code exactly", "why can't you find the callers", "use the language server", or names the systems of a project ("this is python and postgres"), and at the start of work in a project with no stack.lock yet.
---

# Inspect Stack

If the `simple-english` skill is available, follow it for everything you write for the user.

Find out which bundles of providers a project needs, enable the ones that the user agrees to, help the user make each one work, check that it works, and record the result. Other skills then use the providers of the enabled bundles, through their capabilities, without a change to those skills.

This skill is a recipe with the playbook shape: its steps name its own provider, the resolver script `scripts/resolve.py`. Step 4 is a loop. The resolver needs Python 3.11 or later and no model: the same inputs give the same result.

## Input and output

- **The project.** A folder, usually the root of a git repository. Default: the current project.
- **The user's word.** The systems that the user names ("python", "postgres"), and the answers to each question. The user's word wins over detection, over each recorded choice, and over each default.
- **The output.** The project's `stack.lock`, and a short report to the user: the enabled bundles, the provider of each capability with its exactness, what the environment can do, and what is still open.
- **Side effects.** The resolver writes only in its own state folder, outside the project, and the home pins file when the user picks that layer. It installs nothing, and it writes nothing into the project. The user runs each setup step. Run a step yourself only when the user explicitly asks you to, and show the exact command first.

## Words

- **Bundle:** a skill folder with a `SKILL.md` (the knowledge: how to use each provider, and what it misses) and a `bundle.toml` (the declaration: its signals, the bundles that it requires, the capabilities that it provides, what it asks the user, and its checks). The resolver finds each bundle by its declaration, so a new bundle needs no change here. [references/declarations.md](references/declarations.md) has the format.
- **Signal:** a fact that the resolver can verify cheaply, such as "`pyproject.toml` exists" or "`pyright-langserver` is on the PATH". Detection reads only the files that the declarations name, never the whole project. A signal is a hint, never a decision.
- **Suggestion:** a bundle whose signals hold, which the user has not decided on.
- **Ask:** something that a bundle needs, asked as a tool or an outcome, never as a method: "This bundle uses pyright. Do you have it?", not "make a venv".
- **Check:** the doctor's test of an ask's outcome: present, working, and reachable. Most checks are scripts. A check marked `by = "agent"` needs a tool that only the agent has in the session, such as the session's language-server tool, so you run it.
- **Layer:** where a choice is recorded. From low to high: home (each project of this user), project (the team's committed `.ezskills/stack.toml`), project-local (this machine's `stack.lock`), session, and the prompt. A higher layer wins. [references/stack-lock.md](references/stack-lock.md) has the paths and the format.

## Settings

- `<inspect-stack.projects>` is the `projects` setting under `### inspect-stack` in `~/.ezskills/config/init.md`, or `~/.ezskills/projects` if it is not set. The project's state is `<inspect-stack.projects>/<key>/`, where the key comes from the git remote `origin` (`github.com-apache-superset`), or from the path when there is no remote. The environment variable `EZSKILLS_PROJECTS` overrides it, for tests.
- `<inspect-stack.registry>`: more folders to search for bundles, separated by commas. The resolver also searches the folder that holds this skill, `~/.claude/skills`, and `~/.agents/skills`.
- `<inspect-stack.pins>`: the home layer's file, or `<data>/inspect-stack/pins.json` if it is not set. `<data>` is the `data` setting of the init file, or `~/.ezskills/data`.

The resolver reads these from the init file itself, because a session-start hook runs it with no agent. `--init`, `--projects`, and `--data` override them.

## Steps

Run the resolver as `python3 <this skill's folder>/scripts/resolve.py <subcommand> --project <root>`, with `--session <id>` when the session has an id. Each subcommand prints text for you to read; add `--format json` for the full data.

### 1. Resolve

Run `resolve`. It reports what detection found, with the evidence for each bundle, the enabled bundles with their last health check, and the suggestions. If the user named a provider in the prompt ("use text search"), pass it as `--pin <capability>=<provider>`: it wins over each layer.

If the lock was fresh (nothing changed since the last run) and no suggestion is open, go to step 4 only when the user asked for a check; otherwise report and stop.

Done when you have the report.

### 2. Confirm the systems with the user

Tell the user what detection found, with its evidence, such as "Python: `pyproject.toml`, `setup.py`". Say that it is a hint. Then ask, for each suggestion: enable, decline, or later. The user can also name systems that detection did not find. Each named system enables the bundle that declares it (`systems` in its declaration).

Ask where to record each choice. The default is project-local: this project, on this machine. Home records it for each project; session records it until the session ends. The team's file `.ezskills/stack.toml` is the user's to edit and commit.

Record each choice with `decide --bundle <bundle or system> --choice enable|decline|later --layer <layer>`. A declined bundle is not suggested again until its signals change. "Later" lasts for the session when recorded there, else the bundle is suggested again next session. The resolver enables a required bundle with the bundle that requires it: say so when you ask.

Done when each suggestion has the user's choice, or the user stops.

### 3. Interview, one ask at a time

For each enabled bundle, run `asks --bundle <bundle>`. Ask the user the one marked **next**, in its own words, and wait for the answer. Offer what the resolver found ("I found `.venv` here: is it the one?"). Record each answer that has a value, such as a path, with `answer --bundle <bundle> --ask <id> --value <answer>`. An ask marked "the agent does this one" is yours: do it, and record it the same way.

Do not install or change anything yourself. If the user asks how to set something up, do step 4's search of the project's docs, and quote what they say.

Done when each ask is answered, or the user says to check what there is.

### 4. Run the doctor, and fix with the user

Run `doctor`. It runs each scripted check, and prints a checklist: **ok**, **MISSING**, **FAILED**, or **skipped** (a check that it needs failed first), with how to fix each one. It records the results in `stack.lock`.

For each check that the agent runs, do it as the bundle's provider file says, with the tool that the session has, and record it with `check --bundle <bundle> --id <id> --status ok|failed --detail "<what ran, and what it found>"`. You ran it yourself, so the detail says what you ran and saw, as evidence. If the session has no tool that can do it, record it as missing with that reason.

For each check that fails, find the project's own setup steps first: run `docs --bundle <bundle> --ask <id>`, read the matching doc, and quote its step to the user with its path and line. Record the source with `answer --bundle <bundle> --ask <id> --doc <path:line> --quote "<the step>"`, so that the next session uses it. Only when the project documents nothing, offer a generic step from your own knowledge, and say that it is generic. The user runs it, and tells you when it is done. Some changes need a new session, such as a language server that must start again with a new environment: say so, and continue in the new session from step 1.

Run the doctor again after each fix. Stop when each check that is not optional is ok, or when the user stops, or when the same check fails twice in a row after the user's fix: then report it as not reached, with the last result and the project doc that you followed.

Done when the doctor's checklist has no MISSING or FAILED check that the user wants, or the loop stopped as above.

### 5. Report

Tell the user:

- **Enabled:** each bundle, and the layer that enabled it.
- **Capabilities:** the provider of each capability, its exactness, why it was chosen, and "degraded" when a more exact provider is not usable, with the reason.
- **Can:** what the environment can do, such as "navigate exactly: yes" and "run tests: no, pytest is not installed", from the last doctor run.
- **Open:** each ask that is not done, with the project doc that says how.
- **The lock:** the path of `stack.lock`.

Done when the user has the report.

## How other skills use the stack

A consumer names a capability, such as code navigation, and never a bundle. When the session has a stack, `resolve --summary` prints it: each enabled bundle with a pointer to its `SKILL.md`, the provider of each capability with a pointer to its provider file, and what the environment can do. Load a bundle's files only when a task needs that capability. Record the provider next to each result, and its exactness, so that a reader knows how certain the result is. To record which providers the session used, run `use --capability <cap> --provider <provider>`.

A provider is bound in this order: the user names it in the prompt, then a pin in the highest layer, then the more specific bundle (a bundle that requires another is more specific), then the more exact provider, then the fallback (a bundle that applies always). A provider with checks is usable only when they passed in the last doctor run in this checkout. When none is usable, the capability has no provider, and the consumer uses its own fallback.

## At the start of a session

A session-start hook can run the resolver: it runs the quick checks, and prints the enabled stack with its last health check, a note for each check that passed before and fails now, and one line when new suggestions exist. It prints names and pointers, never the bodies of skills. [references/session-start-hook.md](references/session-start-hook.md) shows how to install it. Without the hook, run step 1 when work starts in a project.
