# Know the system

Find how the system solves similar problems today. Trace everything that the change can affect, from end to end, through the code and the data.

## Why

The most expensive surprises are the places that nobody knew about: a report that reads the same table, or a job that depends on the old value.

## What to reach

- **You know how the system does something similar today,** from the request to the storage, and why it does it that way.
- **You found everything that the change can affect.** This covers what calls the code and what reads the data, also outside this codebase. Keep following the links until a new search finds no new place.
- **You know how each part of the stack behaves where the change touches it,** from libraries to how the system is built, deployed and run.
- **Each claim that the design depends on is one that you verified** in the code or the data. This holds also for claims that came from someone else's research.

## Example

The change adds a new order status. The code has one place that sets the status. The data has three more readers: a nightly report, a search index, and a partner feed. Each one has to know the new status.
