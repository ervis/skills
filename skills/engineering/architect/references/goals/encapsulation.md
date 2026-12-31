# Encapsulation

Callers need to know as little as possible, so the code behind the call can change freely.

## Why

Everything that a caller knows is something that you cannot change alone. A small surface keeps later changes small.

## What to reach

- **A caller can use the part from its description alone.** The call is in the words of the caller, and it returns what the caller needs.
- **The inside can change, and no caller notices.** Test this in your mind with a real change, such as a different storage or a different partner.
- **Each new part is clear as a closed box.** The design says what a caller asks for, what comes back, and what can go wrong.

## Example

A caller asks the shipping part for "the delivery date of this order". It does not know that the date comes from a partner, or that it is cached. The partner can change, and the caller stays the same.
