# Tidy first

When a small cleanup makes the change easier, do the cleanup first, as a separate step that keeps the behavior the same. Then make the change.

## Why

A cleanup and a new behavior in one step hide each other. Apart, each one is easy to check: the first changes nothing that a user sees, and the second is small. The idea comes from Kent Beck: make the change easy, then make the easy change.

## How to apply it

- Ask what would make this change easy, such as a function that is split, or a rule that is moved to one place.
- Keep the cleanup to what this change needs.
- Make it a separate step, with the existing tests passing before and after.
- When the code has no tests, add tests for the current behavior first.
- Compare the cost: when the cleanup is bigger than the change, propose it as its own task.

## How to check it

- The cleanup step changes no behavior.
- The step after it is clearly smaller because of it.

## Example

A new payment type has to be added in a rule that is copied in three places. Step 1 moves the rule to one place, and every test still passes. Step 2 adds the payment type there, in one line.
