# Where to look, and what to probe

These are suggestions. For each target, pick the places and the probes that fit it. Do not run the full list. Record each one that you used, and what it found.

A target has two kinds of usage. Trace both:

- **Code usages:** the code that calls it or wires it.
- **Data usages** (data lineage): the code and the systems that write or read the data that it touches.

A function that writes a column has the two kinds: its callers, and each reader of that column.

## Code: where to look

- **Calls:** callers, imports, subclasses, implementations of an interface, overrides, decorators.
- **Registrations by name:** routes and URL config, CLI commands, scheduled jobs, event and signal handlers, queue consumers, plugin registries, dependency injection setup, package entry points. A search for the function name often misses these, because the link is a string or a convention.
- **The name as a string:** config files, environment variables, feature flags, templates, SQL, API schemas, and a frontend that calls a backend URL.
- **Dynamic calls:** names built from strings, calls by reflection, generated methods.
- **Framework and library callbacks:** lifecycle hooks, middleware, ORM callbacks. Read the library source at the version that the project pins.
- **Timing:** startup, shutdown, retries, and code that runs when an async task ends.
- **Tests:** each test shows a use that someone intended.
- **History:** `git log` and `git blame` show why the target exists and who added each caller.
- **Other repositories and services** that call it.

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
