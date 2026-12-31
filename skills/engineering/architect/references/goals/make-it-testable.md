# Make it testable

Design each step of the change so it can be tested, and the system keeps working after every step.

## Why

A small step that is tested shows an error at once, and close to its cause. A system that works after every step can be released, or stopped, at any point.

## How to apply it

- Split the change into steps that can each be released alone.
- For each step, say what proves it: the input, the expected result, and the level of the test.
- Keep decisions apart from calls to other systems, so the decisions can be tested directly.
- When data or a contract changes, support the old and the new form until every reader has moved. Remove the old form as the last step.
- Use the kinds of test that the system has already.

## How to check it

- Each step has a test that can fail.
- After each step, the old and the new code can run side by side.
- Each invariant of the design has a test.

## Example

A column gets a new format. Step 1 adds a new column and writes both. Step 2 fills the old rows, and compares. Step 3 moves the readers. Step 4 removes the old column. The system works after each one.
