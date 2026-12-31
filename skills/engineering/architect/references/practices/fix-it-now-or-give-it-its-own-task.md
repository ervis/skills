# Fix it now or give it its own task

When you find a problem that is already in the system, fix it now if your change can only be correct with that fix. Otherwise, design around it and propose a separate task for it, with what the problem costs.

## Why

A change that also repairs other things is hard to review and hard to undo. A problem that nobody writes down is found again by the next person.

## What to reach

- **You can answer one question about each problem that you found:** with this problem still there, can the change give the correct result?
- **When it cannot, the fix is part of the design,** as its own step before the change.
- **When it can, the change leaves the problem as it is, and no worse.** The proposed task is under **Open**, and says enough for someone to decide if it is worth doing: what is wrong, where, and what it costs.

## Example

The change adds a monthly total. Some old rows have no currency, so the total would be wrong. Filling the currency is part of the design. The same table also has a confusing column name. That is a separate task.
