# Flag what you disagree with

When you disagree with an existing pattern, follow it, and say what you would do differently and why, so the person responsible for the code can decide.

## Why

A pattern that looks wrong can have a reason that the code does not show. If it is really wrong, the person responsible can change it everywhere. One different part makes the system harder to understand, and leaves the old pattern in place.

## What to reach

- **You looked for the reason behind the pattern,** in the history and the documentation, before you called it wrong.
- **The design follows the pattern.** When the pattern breaks correctness or security for this change, it is a problem to fix. See [Fix it now or give it its own task](fix-it-now-or-give-it-its-own-task.md).
- **The person responsible can decide from your note.** It is under **Open**, and says what you would do, what the pattern costs today, and what it takes to move the whole system.

## Example

Each part of the system reads settings directly from the environment. You prefer one settings part. The new code reads the environment too. The design notes that two settings were misspelled last year, and that moving all of them to one place is about two days of work.
