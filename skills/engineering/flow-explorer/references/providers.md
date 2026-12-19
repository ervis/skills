# Providers

The steps of flow-explorer name no tool. Each search and probe that they need is listed below, with the providers that carry it out in common environments, ranked most exact first. The last provider of each list is the fallback.

Bind at run time: use the most exact provider that this session has, and record which one you used, so that a reader knows how exact each result is. These are the providers that we thought of. There may be more: record each other provider that you use.

## Search for references to a symbol

1. **A language server:** `find references`, `go to implementation`, the call hierarchy, and the type hierarchy.
2. **The compiler or the type checker:** rename the target or change its signature in a copy, build, and record each error.
3. **Text search,** such as grep or ripgrep, for each form of the name. It also reaches the name as a string, and it misses names that the code builds at run time.

## Observe what runs

1. **A debugger:** a breakpoint at the target, and the stack at each stop.
2. **App traces** from a tracing tool: the spans that pass the target, in a test run or a real run.
3. **A temporary stack print** at the target.

## Which tests reach the target

1. **A coverage tool** that records coverage for each test.
2. **Each test alone,** with a temporary stack print at the target.

## Data: readers, writers, and what depends on the data

1. **The database catalog:** the views, constraints, triggers, and functions that depend on a table or a column, such as the information schema or the dependency tables of the database.
2. **The query logs and the query statistics** of the database.
3. **Text search** for the table name and the column name, in the code, the SQL, the migrations, and the config.

## Real traffic

1. **App traces and metrics** from production.
2. **Access logs and production logs.**

## History

1. **The version control history:** the log and the blame of a file, such as `git log` and `git blame`.
