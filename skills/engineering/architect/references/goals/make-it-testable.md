# Make it testable

Design each step of the change so it can be tested, and the system keeps working after every step.

## Why

A small step that is tested shows an error at once, and close to its cause. A system that works after every step can be released, or stopped, at any point.

## What to reach

- **Each step proves itself.** The design says what shows that the step works, in the kinds of test that the system uses, and that proof can fail.
- **The build can stop after any step,** and the system still works, with the data and the users that it has at that moment. The old and the new code can run side by side.
- **Each invariant of the design has a proof.**

## Example

A column gets a new format. Step 1 adds a new column and writes both. Step 2 fills the old rows, and compares. Step 3 moves the readers. Step 4 removes the old column. The system works after each one.
