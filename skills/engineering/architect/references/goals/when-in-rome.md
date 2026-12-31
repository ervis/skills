# When in Rome, do as the Romans do

Follow the patterns of the system, so the change looks like it was always there.

## Why

A consistent system tells one story. A person or an agent who learned a pattern once can predict the next place without reading it. A second pattern for the same job breaks that.

## How to apply it

- Find how the system names things, splits work, handles errors, and talks to storage.
- Use the same shape for the new part.
- When the system has more than one pattern for the job, choose the one that the newest or most similar code uses, and say why.
- When a goal such as correctness or security needs something that the pattern does not give, add only that, and say so.

## How to check it

- Each new part names the existing part that it is modeled on.
- A new library, layer, or style has a reason that a goal demands.
- A person who knows the system can guess where each new part lives.

## Example

Every background task in the system uses the same queue and the same retry rule. The new task uses them too, although a different scheduler looks nicer.
