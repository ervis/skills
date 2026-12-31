# Keep the system consistent

When you change how something behaves, find every place it lives and change them all.

## Why

The same rule often lives in several places. If one of them changes, the system gives two answers to the same question, and each one looks right alone.

## How to apply it

- Search for the rule by its meaning, and not only by its name. Copies often have different names.
- Look in the code, the database, the scheduled jobs, the reports, the documentation, and the other systems that have a copy.
- List each place, and what changes there.
- When a place belongs to someone else, name it under **Ready first** or **Open**.

## How to check it

- The design has the full list of places, and how you searched.
- At the end, one question gets one answer everywhere.

## Example

The free delivery limit goes from 50 to 40. The checkout has the rule. So do the cart banner, the email template, and the refund calculation. The design changes all four.
