# When in Rome, do as the Romans do

Follow the patterns of the system, so the change looks like it was always there.

## Why

A consistent system tells one story. A person or an agent who learned a pattern once can predict the next place without reading it. A second pattern for the same job breaks that.

## What to reach

- **A person who knows the system can guess where each new part lives and how it works.** The names, the structure, the errors, and the storage follow what is there.
- **Each new part has an existing part that it is modeled on.** When the system has more than one pattern for the job, the design says which one it follows, and why.
- **Anything that is new to the system is there because another goal needs it,** and the design says which goal.

## Example

Every background task in the system uses the same queue and the same retry rule. The new task uses them too, although a different scheduler looks nicer.
