# Security

Each user and each part of the system can reach only what they need, and private data is protected everywhere it goes.

## Why

A ticket seldom mentions security, so the design has to raise it. Access that is too wide stays invisible until someone uses it.

## What to reach

- **Everyone reaches only what they need.** The design says who can make each request, who can see each record, and which part enforces it. This covers people, other systems, and the parts of this system.
- **Private data is protected from its first step to its last.** You followed it everywhere it goes, including the places where nobody looks for it, such as logs and backups.
- **You looked at the design as someone who wants to misuse it,** and the design has an answer for each way in that you found.

## Example

A new endpoint returns an invoice by its number. A signed-in user can try the numbers of other customers. The design loads the invoice through the account of the user, so an invoice of someone else is "not found".
