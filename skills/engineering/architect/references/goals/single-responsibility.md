# Single responsibility

The change gives each new piece of state one owner, and uses one way to do each task.

## Why

With one owner, a rule about the data lives in one place, and a change to the rule is one change. With two writers, each one has to know the rules, and they drift apart.

## What to reach

- **Each new piece of state has one owner:** the one part that accepts or refuses a change to it, and makes the change. Every other part asks the owner.
- **A future change to a rule lands in one place.** Things that change for the same reason are together, and you can say the job of each part in one sentence.
- **The change uses one way to do each task.** When the system already has several, the design picks one of them.

## Example

A discount can be set from the website and from an import. Both send a request to the pricing part, which checks the limit and saves the discount. A new limit is then a change in one place.
