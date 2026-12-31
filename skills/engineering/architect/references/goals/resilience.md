# Resilience

Design for failure. Prevent what you can, and when something fails, make it visible and leave the system in a correct state.

## Why

Each call to another system, each write, and each long job fails one day. The design decides whether that day is a small delay or damaged data.

## How to apply it

- Go through the flow step by step. At each step, ask what happens if it fails, is slow, or runs twice.
- Prevent: validate early, set time limits, and make a repeated step safe.
- React: retry, undo, or stop, and say which one.
- Say what state the system is in after the failure, and how it gets back to normal.
- Say who sees the failure, and where.

## How to check it

- Each step that can fail has a reaction.
- A crash between any two steps leaves data that is correct, or that the system repairs.
- Each failure reaches a person or a process that acts on it.

## Example

The system saves an order and then sends an email. The email service is down. The order stays saved, the email waits in a queue and is retried, and after the last retry it appears in a list that support reads.
