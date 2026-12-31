# Flag what you disagree with

When you disagree with an existing pattern, follow it, and say what you would do differently and why, so the person responsible for the code can decide.

## Why

A pattern that looks wrong can have a reason that the code does not show. If it is really wrong, the person responsible can change it everywhere. One different part makes the system harder to understand, and leaves the old pattern in place.

## How to apply it

- Look for the reason first, in the history and the documentation.
- Design with the existing pattern.
- Under **Open**, write what you would do differently, what the current pattern costs, and what it takes to move the whole system.
- When the pattern breaks correctness or security for this change, that is a problem to fix. See [Fix it now or give it its own task](fix-it-now-or-give-it-its-own-task.md).

## How to check it

- The design follows the pattern.
- The flag has a cost and a proposal, so that a person can decide from it.

## Example

Each part of the system reads settings directly from the environment. You prefer one settings part. The new code reads the environment too. The design notes that two settings were misspelled last year, and that moving all of them to one place is about two days of work.
