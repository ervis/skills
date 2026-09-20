# Sample: a ticket before grooming

A realistic ticket as a product owner would write it. Paired with
[`example-ticket-after.md`](./example-ticket-after.md), which is the same ticket
once groomed. Read both together - the gap between them is what this skill does.

Nothing here is wrong. It is a product owner doing their job: stating what the
business wants. What it does not carry is anything only they can decide but did
not think to mention, and that is what grooming goes after.

---

**SUP-7214 - Custom email branding for alerts and reports**

Type: Story
Reporter: Product
Priority: High

**Description**

Customers on our enterprise tier have told us repeatedly that the emails
Superset sends look like they come from Superset, not from them. When they
forward a scheduled dashboard to a client, it undercuts them.

We want customers to be able to provide their own email template so the alerts
and scheduled reports they send carry their own branding - logo, colours, their
own wording around the content.

This came up in three renewal conversations this quarter and is blocking the
deal with [large customer].

**Requirements**

- Users can supply their own HTML email template
- Their branding assets (logo etc.) show in the email
- Applies to alerts and scheduled dashboards
- Should look good in Outlook and Gmail

**Acceptance**

- A customer can upload their branding and the emails use it
- The emails still contain the report content
