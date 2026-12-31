# Encapsulation

Callers need to know as little as possible, so the code behind the call can change freely.

## Why

Everything that a caller knows is something that you cannot change alone. A small surface keeps later changes small.

## What to reach

- **A caller can use the part from its description alone.** The call is in the words of the caller, and it returns what the caller needs.
- **The inside can change, and no caller notices.** Test this in your mind with a real change, such as a different storage or a different partner.
- **Each new part is clear as a closed box.** The ten words below help you to describe it. Use the ones that matter for the part.

## Example

A caller asks the shipping part for "the delivery date of this order". It does not know that the date comes from a partner, or that it is cached. The partner can change, and the caller stays the same.

## Ten words that describe a part

| Word | What it says |
|---|---|
| Responsibility | The one job of the part |
| Owner | The part that accepts or refuses a change to the state, and makes it |
| Request | What starts the work: a call, an event, or a timer, from a person or a system |
| Response | What the requester gets back when it works. It can be empty. |
| Errors | What the requester gets back when it does not work |
| Side effects | What else changes in the world, such as a sent message |
| Persistent state | What the part remembers after the request ends |
| Collaborators | The other parts that it asks for information, or gives work to |
| Constraints | The limits that it works within, such as time, size, or law |
| Invariants | What is always true, before and after each request |
