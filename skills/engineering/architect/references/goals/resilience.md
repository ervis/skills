# Resilience

Design for failure. Prevent what you can, and when something fails, make it visible and leave the system in a correct state.

## Why

Each call to another system, each write, and each long job fails one day. The design decides whether that day is a small delay or damaged data.

## What to reach

- **You know every way that this flow can break,** and the design prevents the ones that it can.
- **For each of the others, the system ends in a correct state.** This holds also when it stops between any two steps. The design says how it gets back to normal, and whether that needs a person.
- **Someone who can act learns about each failure,** before the users have to report it.

## Example

The system saves an order and then sends an email. The email service is down. The order stays saved, the email waits in a queue and is retried, and after the last retry it appears in a list that support reads.
