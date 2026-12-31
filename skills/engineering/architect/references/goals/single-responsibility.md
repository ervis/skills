# Single responsibility

The change gives each new piece of state one owner, and uses one way to do each task.

## Why

With one owner, a rule about the data lives in one place, and a change to the rule is one change. With two writers, each one has to know the rules, and they drift apart.

## How to apply it

- For each new piece of state, name its owner: the one part that accepts or refuses a change to it, and makes the change.
- Let every other part ask the owner.
- Give each part one job that fits in one sentence.
- Keep together the things that change for the same reason.
- When the system already does a task in more than one way, use one of those ways.

## How to check it

- Each new piece of state has exactly one part that writes it.
- A likely future change to a rule lands in one place.
- The change adds no second way to do a task.

## Example

A discount can be set from the website and from an import. Both send a request to the pricing part, which checks the limit and saves the discount. A new limit is then a change in one place.
