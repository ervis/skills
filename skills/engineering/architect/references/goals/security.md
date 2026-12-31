# Security

Each user and each part of the system can reach only what they need, and private data is protected everywhere it goes.

## Why

A ticket seldom mentions security, so the design has to raise it. Access that is too wide stays invisible until someone uses it.

## How to apply it

- For each request, say who can make it, and where the system checks that.
- Check the right to this one record, and not only that the user is signed in.
- Treat data from outside as untrusted until the system validates it.
- Follow private data through the whole flow: storage, logs, messages, exports, backups, and other companies.
- Give each part the smallest rights that let it work.

## How to check it

- Each new entry point names its access check.
- Each place that holds private data is listed, with its protection and how long the data stays.
- Secrets live where the system keeps its secrets.

## Example

A new endpoint returns an invoice by its number. A signed-in user can try the numbers of other customers. The design loads the invoice through the account of the user, so an invoice of someone else is "not found".
