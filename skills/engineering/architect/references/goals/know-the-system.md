# Know the system

Find how the system solves similar problems today. Trace everything that the change can affect, from end to end, through the code and the data.

## Why

The most expensive surprises are the places that nobody knew about: a report that reads the same table, or a job that depends on the old value.

## How to apply it

- Find the nearest similar feature, and read it from the request to the storage.
- Follow the code in both directions: what calls the changed part, and what it calls.
- Follow the data: everything that reads or writes the same tables, files, messages, and caches, also outside this codebase.
- Look at history when a choice looks strange. The commit often says why.
- Use research that exists already, and verify the claims that the design depends on.

## How to check it

- Each affected place is listed, with what changes there, or why nothing changes.
- The list includes readers of the data, and not only callers of the code.
- Each claim has a location that you read.

## Example

The change adds a new order status. The code has one place that sets the status. The data has three more readers: a nightly report, a search index, and a partner feed. Each one has to know the new status.
