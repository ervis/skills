# Example test plan

This is a full `test-plan.md` for a small feature. The owner of a report shares it with members of the same workspace.

Look at these parts:

- `Report#viewable_by?` has an expected contract change. It tells the implement step which failures of old tests are expected.
- **Clients** shows why `Report#share_with` is public. The Slack module imports it.
- The cases for the rules are on the `interface` level. The `top` level has only the goal cases and the HTTP responses (TC-1.5).
- Each case copies the rule that it guards. Thus, the implement step can write the tests from this file only.

````markdown
# Test plan

## Approach
The owner of a report shares it with members of the same workspace.
All sharing rules live in `Report#share_with`. The controller only
maps its result to HTTP. The member gets an email.

## Public interfaces

### POST /reports/:id/shares
**Level**: top
**Clients**: web app, mobile app
**Contract**: The owner sends a member id. Response 201 with
`{ member_id, report_id, shared_at }` for a new share, 200 with the
same body for an existing share, 403 if not the owner, 422 with
`{ error }` if a rule fails.
**Expected contract change**: none (new endpoint)

### Report#share_with(member, by:)
**Level**: interface
**Clients**: the shares controller, the Slack module (imports it to
share from Slack)
**Contract**: Returns `:created` or `:already_shared`. Raises
`Report::NotAllowed` if `by` is not the owner. Raises
`Report::InvalidMember` if the member is not in the workspace. Sends
one email for `:created` only.
**Expected contract change**: none (new method)

### Report#viewable_by?(user)
**Level**: interface
**Clients**: the reports controller, the search module
**Contract**: True for the owner and for workspace admins.
**Expected contract change**: also true for shared members. Existing
tests that expect `false` for a non-owner member can fail if that
member now has a share. Any other failure is a probable bug.

## Outside dependencies
| Dependency | How tests control it | Contract test or source of truth |
|---|---|---|
| Database | real, clean for each case | - |
| Email | background job runs in the test; check the test mail box | Rails mail delivery, no fake |

## Known gaps
- Two shares of the same report at the same moment. Not in scope: the
  design accepts the rare duplicate email.

## Slice 1: Share a report and view it
The owner shares a report with a workspace member. The member can
view it, but cannot edit it.

### Goal case
**Interface**: POST /reports/:id/shares (top)
**Given** Alice owns report R. Bob is in her workspace.
**When** Alice posts to `/reports/R/shares` with Bob.
**Then**:
- the status is 201
- the body has Bob's id and R's id
- Bob's `GET /reports/R` returns 200

### Cases
#### TC-1.1 A non-owner cannot share
**Interface**: Report#share_with (interface)
**Guards**: "Only the owner can share the report."
**Given** Alice owns R. Carol is in the workspace.
**When** Carol shares R with Bob.
**Then**:
- it raises `Report::NotAllowed`
- Bob has no share

#### TC-1.2 A member of another workspace cannot get a share
**Interface**: Report#share_with (interface)
**Guards**: "The member must be in the same workspace as the report."
**Given** Alice owns R. Dan is in another workspace.
**When** Alice shares R with Dan.
**Then**:
- it raises `Report::InvalidMember`
- Dan has no share

#### TC-1.3 Sharing two times gives one share
**Interface**: Report#share_with (interface)
**Guards**: "Sharing with the same member two times gives one share."
**Given** Alice shared R with Bob.
**When** Alice shares R with Bob again.
**Then**:
- it returns `:already_shared`
- Bob has one share

#### TC-1.4 A shared member can view, but not edit
**Interface**: Report#viewable_by? (interface)
**Guards**: "A shared member can view the report, but cannot edit it."
**Given** Alice shared R with Bob.
**When** we ask if Bob can view R, and if Bob can edit R.
**Then**:
- `viewable_by?(bob)` is true
- `editable_by?(bob)` is false

#### TC-1.5 The endpoint maps each result to HTTP
**Interface**: POST /reports/:id/shares (top)
**Guards**: the HTTP contract above.
**Given** the situations of TC-1.1, TC-1.2, and TC-1.3.
**When** Alice or Carol posts to `/reports/R/shares`.
**Then**:
- not the owner: 403
- a rule fails: 422 with the error
- an existing share: 200 with the share

## Slice 2: Email the member
The member gets an email when a report is shared with him or her.

### Goal case
**Interface**: POST /reports/:id/shares (top)
**Given** Alice owns R. Bob is in her workspace.
**When** Alice posts to `/reports/R/shares` with Bob, and the
background jobs run.
**Then**:
- Bob has one email
- the subject has R's title
- the body has a link to R

### Cases
#### TC-2.1 No second email for a duplicate share
**Interface**: Report#share_with (interface)
**Guards**: "Sends one email for `:created` only."
**Given** Alice shared R with Bob, and Bob got the email.
**When** Alice shares R with Bob again, and the jobs run.
**Then**:
- Bob has exactly one email in total

#### TC-2.2 No email when sharing fails
**Interface**: Report#share_with (interface)
**Guards**: "Sends one email for `:created` only."
**Given** the situation of TC-1.1.
**When** Carol shares R with Bob, and the jobs run.
**Then**:
- the mail box is empty

## Findings
None.
````
