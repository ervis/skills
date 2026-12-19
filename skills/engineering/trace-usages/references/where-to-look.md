# Where to look, and what to probe

These are the places that we thought of. There may be more. Check at least every one of these, and record each other place that you find.

Use this list in the sweep, when the trace seems done. For each item, for code and for data, ask: is it covered already, and does it apply to this target? Run each item that applies and is not covered, and record what it found. Record each item that you skip, with a short reason, such as "no data touched" or "no queues in this project".

Each list serves upstream and downstream: the same search finds callers and callees, writers and readers. This file says where to look. `reference-kinds.md` says which kinds of reference to enumerate. Trace code and data, each time. Tracing data is also called data lineage.

## Code: where to look

- **Calls:** callers, imports, subclasses, implementations of an interface, overrides, decorators.
- **Registrations by name:** routes and URL config, CLI commands, scheduled jobs, event and signal handlers, queue consumers, plugin registries, dependency injection setup, package entry points. A search for the function name often misses these, because the link is a string or a convention.
- **The name as a string:** config files, environment variables, feature flags, templates, SQL, API schemas, and a frontend that calls a backend URL.
- **Dynamic calls:** names built from strings, calls by reflection, generated methods.
- **Framework and library callbacks:** lifecycle hooks, middleware, ORM callbacks. Read the library source at the version that the project pins.
- **Timing:** startup, shutdown, retries, and code that runs when an async task ends.
- **Tests:** each test shows a use that someone intended.
- **History:** `git log` and `git blame` show why the target exists and who added each caller.
- **Other repositories and services** that reference it.

## Code: probes

- **Stack at the target:** print the call stack at the target, then start each entry point that you found, and see which ones reach it.
- **Coverage per test:** find which tests run the target.
- **Break it on purpose:** rename it, or make it raise an error. See what the type checker, the build, and the tests report.
- **Turn it off:** turn off the flag or the config that enables it, and see what changes.
- **Real usage:** access logs, app traces, and production logs show how often each path runs, and which code never runs.

## Data: where to look

- **Writers and readers:** ORM models, raw SQL, migrations, stored procedures, triggers.
- **Derived data:** views, materialized views, caches, search indexes, copies of the value in other tables.
- **Downstream consumers:** reports, dashboards, saved queries, ETL and scheduled jobs, analytics events, exports, data warehouses.
- **Data in motion:** API payloads, queue messages, webhooks, files, and other services that use the same tables.
- **Data at rest:** rows that are already stored, with old shapes or old values. A change that is safe for new data can break old rows. Look for backfills too.

## Data: probes

- **Query the real data, read only:** counts, distinct values, nulls, and odd shapes.
- **Query logs and statistics** of the database: which queries touch the data.
- **Dependency info of the database:** the views and the constraints on a column.
- **Break it in a copy:** rename or drop the column in a test database, then run the tests and the jobs.
- **Search logs and payload samples** for the field name.

Never change data in a production or staging environment. Break things only in a copy.
