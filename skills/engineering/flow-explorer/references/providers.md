# Providers

The steps of flow-explorer name no tool. Each search and probe that they need is listed below, with the providers that carry it out in common environments, ranked most exact first. The last provider of each list is the fallback, and it applies always.

Each provider has an **applies when** line: signals that you can verify in the project or the session. Bind each search and probe in this order:

1. A provider that the user names in the prompt wins over each other source.
2. Otherwise, a profile of the environment, if there is one, pins the provider.
3. Otherwise, each provider whose signals hold opts in. When several opt in, take the more specific one, then the more exact one.
4. Otherwise, the fallback.

Record which providers opted in and the signal for each, and record the provider next to each result, so that a reader knows how exact each result is. These are the providers that we thought of. There may be more: record each other provider that you use, with its signal.

## Search for references to a symbol

1. **A language server:** `find references`, `go to implementation`, the call hierarchy, and the type hierarchy.
   Applies when: a language server for the target's language is installed, and it starts for this project.
2. **The compiler or the type checker:** rename the target or change its signature in a copy, build, and record each error.
   Applies when: the language is compiled or type-checked, and the project builds in this session.
3. **Text search,** such as grep or ripgrep, for each form of the name. It also reaches the name as a string, and it misses names that the code builds at run time.
   Applies when: always (the fallback).

## Observe what runs

1. **A debugger:** a breakpoint at the target, and the stack at each stop.
   Applies when: a debugger for the language is installed, and the code can run under it in this session.
2. **App traces** from a tracing tool: the spans that pass the target, in a test run or a real run.
   Applies when: the project's dependencies or config include a tracing library, and its traces can be read in this session.
3. **A temporary stack print** at the target.
   Applies when: the code can run in this session (the fallback).

## Which tests reach the target

1. **A coverage tool** that records coverage for each test.
   Applies when: the project's dependencies include a coverage tool for its test framework.
2. **Each test alone,** with a temporary stack print at the target.
   Applies when: the tests can run in this session (the fallback).

## Data: readers, writers, and what depends on the data

1. **The database catalog:** the views, constraints, triggers, and functions that depend on a table or a column, such as the information schema or the dependency tables of the database.
   Applies when: the database config of the project names its engine, and a database of the project can be reached read only in this session.
2. **The query logs and the query statistics** of the database.
   Applies when: the database has query logging or query statistics turned on, and you can read them.
3. **Text search** for the table name and the column name, in the code, the SQL, the migrations, and the config.
   Applies when: always (the fallback).

## Real traffic

1. **App traces and metrics** from production.
   Applies when: the project sends traces or metrics to a service that you can read.
2. **Access logs and production logs.**
   Applies when: you can read the logs of a running environment.

## History

1. **The version control history:** the log and the blame of a file, such as `git log` and `git blame`.
   Applies when: the project is in a version control repository.
