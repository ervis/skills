# Bundle declarations

A bundle is a skill folder with two files:

- `SKILL.md`: the knowledge. Its frontmatter has only `name` and `description`, as for every skill. Its body and its reference files say how to use each provider and what it misses. An agent loads them only when a task needs them.
- `bundle.toml`: the declaration that the resolver reads. The format is `ezskills-bundle/1`.

The resolver finds a bundle by its `bundle.toml`, in each registry folder, up to three levels deep. It skips `draft`, `deprecated`, `in-progress`, and hidden folders. The first folder that holds a name wins. So a new bundle is a new folder: nothing in inspect-stack changes.

## The fields

```toml
format = "ezskills-bundle/1"     # required; a new major version is a new format
name = "bundle-python"           # required; the same as the folder name
systems = ["python"]             # the names that a user says for it ("enable python")
summary = "Python: exact code navigation, and the project's tests."
requires = []                    # bundles that it needs; enabled with it

[applies_when]                   # a signal; see "Signals"
any = [ { file = "pyproject.toml" }, { glob = "*.py" } ]

[[provides.code-navigation]]     # a capability, with its providers ranked most exact first
provider = "python-language-server"
via = "the session's language-server tool, with pyright"
exactness = "exact"              # exact | partial | approximate
file = "references/code-navigation-language-server.md"   # how to use it
covers = ["references", "incoming calls"]
misses = ["names built at run time"]                      # its blind spots
needs = { any = [ { tool = "pyright-langserver" } ] }     # a signal: the tools that it needs
checks = ["venv", "deps", "navigation"]  # usable only when these passed in the last doctor run

[[asks]]                         # what it needs from the user, in order
id = "environment"
ask = "pyright needs a Python environment with the project's dependencies. Do you have one? Tell me its path."
kind = "path"                    # path | text | confirm (the default)
value = "venv"                   # the answer becomes the value {venv}, a pin
candidates = ["{project}/.venv", "$VIRTUAL_ENV"]  # offered when they exist
needs = ["pyright"]              # asks that must be done first
check = ["venv", "deps"]         # the checks that show it is done
doc_terms = ["venv", "requirements", "pip install"]  # what to search the project's docs for
optional = false
by = "user"                      # or "agent": the agent does it

[[checks]]                       # the doctor runs these in order
id = "deps"
name = "the project's declared dependencies are installed"
needs = ["venv"]                 # values that it needs; MISSING without them
after = ["venv"]                 # checks that must pass first; skipped otherwise
script = "scripts/doctor.py"     # prints {"status", "detail", "fix"} as its last line
args = ["deps", "--venv", "{venv}"]
# or: run = "{venv}/bin/python --version"  (ok when it exits 0)
# or: by = "agent" with how = "...": the agent runs it, and records it
deep = false                     # a deep check is skipped by the quick doctor of a hook
timeout_s = 60
can = "run-tests"                # records "can run-tests: yes|no" from this check
fix = "install the project's dependencies, as its docs say"
```

Placeholders in `ask`, `run`, `args`, `how`, `fix`, and `candidates`: `{project}` (the project root), `{home}`, and each value that the user gave, such as `{venv}`.

## The rules for a declaration

- **Ask for tools and outcomes, never a method.** "This bundle uses pyright. Do you have it?" lets the user use the project's way. A bundle has no install commands: when a check fails, the agent finds the project's own steps through `doc_terms`, and offers a generic step only when the project documents none.
- **Each provider declares what it misses.** The agent marks each result with the provider's exactness, and lists its blind spots.
- **A check never changes the project.** It writes no bytecode, no caches, and no config, and it installs nothing.
- **Detection stays cheap.** `applies_when` reads only files at known paths, and globs without `**`. Deep indexing is the language server's job.

## Signals

| Signal | Holds when |
|---|---|
| `{ always = true }` | always: the bundle is a fallback |
| `{ file = "Gemfile.lock" }` | the file or folder exists at the project root |
| `{ file = "Gemfile.lock", contains = "rails" }` | the file has the text (first 1 MiB) |
| `{ file = "config/database.yml", matches = "adapter:\\s*postgresql" }` | the file matches the regular expression |
| `{ glob = "*.py" }` | a file matches; no `**` |
| `{ tool = "psql" }` | the program is on the PATH |
| `{ any = [...] }`, `{ all = [...] }`, `{ not = {...} }` | the combinations |

Two more are for `needs` and checks, never for detection: `{ path = "{venv}/bin/python" }` (the path exists) and `{ cmd = "..." }` (the command exits 0).

The resolver hashes each file that a signal read, and each tool that it looked up, into the fingerprint of the resolution. When none of them changes, the next run reuses the lock.

## The team's file

`.ezskills/stack.toml` in the project is the project layer: choices that the team commits. The resolver reads it, and never writes it.

```toml
format = "ezskills-stack-pins/1"

[bundles.bundle-python]
choice = "enable"

[providers]
code-navigation = "python-language-server"
```

## An example for later: a Postgres bundle

Not in this release. It shows what a bundle for a database asks:

```toml
format = "ezskills-bundle/1"
name = "bundle-postgres"
systems = ["postgres", "postgresql"]
summary = "Postgres: the database catalog (views, constraints, triggers that depend on a table or column), read only."

[applies_when]
any = [
  { file = "config/database.yml", matches = "adapter:\\s*postgres" },
  { file = "docker-compose.yml", contains = "postgres" },
  { file = "requirements.txt", contains = "psycopg" },
]

[[provides.data-dependencies]]
provider = "postgres-catalog"
exactness = "exact"
file = "references/data-dependencies-catalog.md"
needs = { tool = "psql" }
checks = ["psql", "connection"]

[[asks]]
id = "psql"
ask = "This bundle uses psql and pg_dump. Do you have them?"
check = "psql"
doc_terms = ["psql", "postgres"]

[[asks]]
id = "connection"
ask = "Which database connection may I use, read only? Tell me its name or URL, without a password in this chat: a service name in ~/.pg_service.conf, or an environment variable."
kind = "text"
value = "connection"
check = "connection"
doc_terms = ["DATABASE_URL", "database.yml", "postgres"]

[[checks]]
id = "psql"
run = "psql --version"

[[checks]]
id = "connection"
needs = ["connection"]
after = ["psql"]
run = "psql {connection} -X -A -t -c 'SET default_transaction_read_only = on; SELECT 1'"
can = "read-database"
```
