# Provider: code navigation with text search

Provides: code navigation. Exactness: approximate.

Applies when: always. It is the fallback. It uses `rg` (ripgrep) when it is on the PATH, else `grep`.

## How

Search each form of the name, as whole words, and read each match to sort it:

```
rg -n -w --hidden -g '!.git' '<name>' <root>        # or: grep -rnw --exclude-dir=.git '<name>' <root>
```

- **Each form of the name:** the plain name, the qualified name (`module.name`, `Class.method`, `Class::method`), an alias (`import x as y`, a re-export), the name as a string (`"name"`, `'name'`, `:name`), and other case styles (`snake_case`, `camelCase`, `kebab-case`, `CONSTANT_CASE`).
- **Definitions:** search the definition keyword with the name, such as `def name`, `class Name`, `function name`, `name =`.
- **Callers:** search `name(`, `.name(`, and the name passed as a value (`callback=name`, `map(name, ...)`). For each match, read the lines around it to find the enclosing function: that is the caller.
- **Implementations and subclasses:** search `class X(Base`, `extends Base`, `implements Base`, `< Base`, and the method name in each subclass.
- Skip generated and vendored folders unless the question needs them. Ripgrep skips what `.gitignore` lists.

## How to report

Mark each result **approximate**, with its `path:line` and the matched line. Sort the matches into: a real reference, a different symbol with the same name, and a mention in a comment or a string. Say how you sorted them.

## What it misses

- **Dynamic dispatch:** a call through a variable, a parameter, or a base type matches the method name on every class that has it. Text search cannot tell which one runs.
- **Reflection:** `getattr`, `send`, `method_missing`, `importlib`, `__getattr__`, dependency injection by name.
- **Names built at run time:** f-strings, concatenation, string tables, routing tables, config files that name a handler.
- **Aliases and re-exports** under another name, unless you search for that name too.
- **False matches:** the same name in comments, strings, and unrelated classes.

When the question needs certainty that text search cannot give, say which language server would give it, and that inspect-stack can enable it.
