# Fix it now or give it its own task

When you find a problem that is already in the system, fix it now if your change can only be correct with that fix. Otherwise, design around it and propose a separate task for it, with what the problem costs.

## Why

A change that also repairs other things is hard to review and hard to undo. A problem that nobody writes down is found again by the next person.

## How to apply it

- Ask: "With this problem still there, can my change give the correct result?"
- If it cannot, the fix is part of the design. Make it its own step, before the change.
- If it can, leave the problem as it is, and make sure that the change does not make it worse.
- Write the separate task: what is wrong, where, and what it costs in errors, time, or money.

## How to check it

- Each fix in the design is one that the change needs to be correct.
- Each other problem is a proposed task under **Open**, with its cost.

## Example

The change adds a monthly total. Some old rows have no currency, so the total would be wrong. Filling the currency is part of the design. The same table also has a confusing column name. That is a separate task.
