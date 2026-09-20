# Sample: the same ticket, ready

[`example-ticket-before.md`](./example-ticket-before.md) after a grooming pass.
The code half is verified against Apache Superset at the time of writing, so the
citations are real rather than illustrative.

Two things to notice. Every line of the business half is something the product
owner can confirm or correct without opening an editor - that is the test for
whether a question was asked in their language. And several decisions that look
technical were settled by reading the code rather than by asking, which is what
keeps the question list down to the few that genuinely need a person.

---

# SUP-7214 - Custom email branding for alerts and reports

## What the business decided

### Intent

Enterprise customers forward scheduled dashboards to their own clients, and a
Superset-branded email undercuts them at the moment they are trying to look
credible. Let them send those emails under their own branding instead.

Named in three renewal conversations this quarter. The value is in the emails
that leave the customer's organisation, which is what tells us where to stop:
this is about how the mail looks to an outside recipient, not about theming
Superset itself.

### Definitions

**Email template** - the wrapper around an alert or report email: the customer's
own header, footer, logo, colours and wording. It surrounds the content Superset
generates; it does not replace it.

**Branding assets** - images the customer already hosts somewhere public, such as
a logo. Superset references them; it does not store or host them.

**The content** - the chart or dashboard image, the data table, the report
description and the link back to Superset. Unchanged by this work.

### Behavior

A template belongs to a single alert or report, set by whoever edits that alert
or report. There is no account-wide default in this version.

The customer writes their template with placeholders for the content, and
Superset fills them in when the email goes out. The available placeholders are:
report name, description, link back to the report, the chart or dashboard image,
the data table, and the time it ran. A template that leaves a placeholder out
simply does not show that piece.

**No template set** - the email is byte-for-byte what it is today. This is the
default and covers every existing alert and report.

**Template is broken** - the email goes out in the standard format instead, and
the failure is recorded against that report's run. An alert firing is more
important than an alert being pretty, and the customer is told what broke the
next time they open the report. Alerts are never dropped because a template did
not render.

**Image cannot be loaded by the recipient** - their mail client shows the
alternative text the customer supplied. Superset does not chase the image.

**Two people editing the same report** - last save wins, as it does for every
other field on a report today.

### Boundary

Out of scope, deliberately:

- Any email other than alerts and scheduled reports. Password resets,
  invitations and system mail stay as they are.
- Hosting or uploading branding assets. Customers point at images they already
  host.
- An account-wide or workspace-wide default template.
- A template editor with preview. Customers paste HTML in this version.
- Plain-text alternative bodies. Superset sends HTML today and continues to.
- Theming the Superset UI itself.

### Authority

Anyone who can already edit an alert or report can set its template. No new
role, and no new permission: the ability to change what an alert sends is
already the ability to change who it goes to.

Recipients see the rendered email and nothing else.

### Existing behavior

Every alert and report today sends a fixed Superset-branded email. All of them
keep doing exactly that, because they have no template set, and nothing about
them is migrated or rewritten.

Customers already rely on two things this must not disturb: the subject line
they may have customised per report, and the fact that alert mail arrives even
when something is misconfigured.

### Constraints

- A template is capped at 64 KB. Larger is rejected when saving, with a message
  saying so. This is comfortably above a realistic branded wrapper.
- Rendering is capped at 2 seconds per email. Past that the standard email goes
  out instead, per the broken-template rule.
- Images may only be referenced from sites an administrator has approved. An
  unapproved image is dropped from the email and the rest still sends. Without
  this, anyone able to edit a report could use Superset's mail to reach inside
  the network or to track recipients.
- Templates are stored with the alert or report and deleted with it. They must
  not contain personal data; they are wrappers, not content.
- No change to send volume.

### Dependencies

None. Everything this needs exists today.

### Acceptance

1. Given an alert with no template, when it fires, then the email is identical
   to the one sent before this change.
2. Given a report with a valid template, when it runs, then the recipient
   receives the customer's header, footer and logo around the usual content and
   link.
3. Given a template referencing an image on an approved site, when the email
   renders, then the image is present; given one on an unapproved site, then
   that image is absent and the rest of the email is intact.
4. Given a template that fails to render, when the alert fires, then the
   recipient still receives the standard email and the failure is visible on
   that report's run history.
5. Given a template of 65 KB, when the user saves, then the save is rejected
   with a message stating the limit.
6. Given a report whose subject line was customised before this change, when it
   runs with a template, then the subject is unchanged.

## How that resolves in the code

Verified against Apache Superset, `master`.

### Components

| What | Where |
|---|---|
| Email body, currently a fixed f-string | `superset/reports/notifications/email.py:181-205` |
| Per-report storage, following the existing subject override | `superset/reports/models.py:182` (`email_subject`) |
| HTML sanitiser allow-list | `superset/reports/notifications/email.py:44-69` |
| Content placeholders already assembled | `superset/reports/notifications/email.py:140-179` |
| API and schema surface for report fields | `superset/reports/api.py:145`, `superset/reports/schemas.py:194,352` |

### Current behavior

- The body is built by string interpolation at `email.py:181-205`. There is no
  template step to hook into; one has to be introduced there.
- `ALLOWED_TAGS` at `email.py:44` does not include `img`, and `ALLOWED_ATTRIBUTES`
  at `email.py:63` permits no `style`. Customer HTML passed through the sanitiser
  as it stands would lose every logo and every colour.
- `process_html_links` (`email.py:154,167`) rewrites outbound links through a
  redirect warning page. It currently runs on the description and the data table.
- Chart images are attached and referenced by content ID, built at
  `email.py:170-179`, so they are already embedded rather than hotlinked.
- Subject is assembled separately at `email.py:227` from configuration plus the
  report name, and is untouched by anything in the body path.
- `ReportSchedule` carries `email_subject` at `models.py:182` and mixes in
  `ExtraJSONMixin` (`superset/models/helpers.py:965`), so per-report text on this
  model is established practice.

### Decisions the code forces

These needed no answer from anyone - the codebase leaves one sane option.

- **The sanitiser stays, with a widened allow-list.** Removing it for customer
  templates would undo the existing protection on report descriptions. `img` and
  a narrow set of style attributes get added; everything else keeps its current
  treatment.
- **The approved-sites rule lands in the sanitiser**, as an `img src` check at the
  same point, rather than as a separate validation pass. That is the only place
  every path to the body already converges.
- **Links inside a template go through the redirect page too**, because
  `process_html_links` sits on the shared body path. Exempting templates would
  mean a customer-supplied link escaping a check that Superset's own description
  links do not.
- **The template renders after content assembly**, at `email.py:181`, so the
  placeholders bind to the values already built at `email.py:140-179` and the
  chart image keeps its content-ID embedding for free.
- **Failure falls back rather than raising.** The notification path treats a
  raised error as a failed send, which for an alert means silence. Catching at
  the render step and reverting to the current body is what keeps the business
  rule above true.

## Open questions

None. This ticket is ready.
