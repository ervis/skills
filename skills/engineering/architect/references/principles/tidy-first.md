# Tidy first

When a small cleanup makes the change easier, do the cleanup first, as a separate step that keeps the behavior the same. Then make the change.

## Why

A cleanup and a new behavior in one step hide each other. Apart, each one is easy to check: the first changes nothing that a user sees, and the second is small. The idea comes from Kent Beck: make the change easy, then make the easy change.

## What to reach

- **The change became easy.** After the cleanup, the step that adds the new behavior is clearly smaller.
- **The cleanup changes nothing that a user can see,** and something proves it. When the code has no tests, the proof comes first.
- **The cleanup is as big as this change needs.** When it costs more than it saves here, it is a task of its own.

## Example

A new payment type has to be added in a rule that is copied in three places. Step 1 moves the rule to one place, and every test still passes. Step 2 adds the payment type there, in one line.
