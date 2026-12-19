---
name: squash-merge-message
description: Writes the commit message for a squash merge of a pull request into the default branch, from the PR's title, description, review discussion, commits and diff. Captures the intent of the PR: a clear subject and a short body that says why it exists, what changed, the decisions and what could break, in the repository's commit style, and drops the noise of the branch commits (fixups, "address review", WIP) instead of a list of them. Shows the message and does not merge. Use it when the user says "squash message", "write the squash commit", "commit message for this PR", "squash and merge", or is about to squash-merge a PR.
---

# Squash Merge Message

If the `simple-english` skill is available, follow it for everything you write for the user.

A squash merge turns the whole PR into one commit on the default branch. The PR description is for the reviewer, before the merge, and lives only on the forge. The squash message lives in every clone for years, and people and agents read it with nothing else at hand. Write what the maintainer needed to accept the PR, minus what only mattered during the review.

## Input

The PR: a number, a URL, or the current branch. Get its title, description, linked issue, conversation, review threads, commits and diff with whatever can read the forge in this session, or with `git log` and `git diff` against the base branch. The review threads often hold the real decisions. If you cannot find the PR, ask the user for it.

## Find the style

If the repository has a commit template (`git config commit.template`, a `.gitmessage`) or a documented message format, follow it. Otherwise run `git log --format=%B -n 20 <default branch>` and copy what the history does:

- the subject form, for example `feat(scope): subject`, `pkg: subject`, or plain text,
- the case of the subject and the length of the lines,
- the PR number suffix, for example `(#34)`, that the forge adds,
- trailers that the project keeps, such as `Co-authored-by:` for other people or `Closes #12`,
- a ticket key in the subject, for example `PROJ-123: subject`. Keep one there only when the history does.

If the history has no clear style, use `<type>: <subject>` with the types `feat`, `fix`, `refactor`, `test`, `docs` and `chore`.

## Write the message

1. **Find the net change.** Read the diff against the base, not the commits one by one. The message describes the end state. A thing that was added and then removed on the branch does not exist in the end state, so it is not in the message.
2. **Find the intent.** Why did the PR exist: what problem, or what was missing? Take it from the description, the issue and the review. If you cannot find it, ask the user one question before you write. Do not make up a reason.
3. **Answer the maintainer's questions.** Write an answer only where the diff does not already show it:
   - *Why does this exist?* The problem first, then what the change does about it.
   - *What does it change?* The subject: one line, in the imperative mood, under 70 characters. When the PR title fits the style and the diff, keep it.
   - *Why this way?* Each decision and each rejected option, with the outcomes of the review. Each fact from people that the change depends on and that no code shows, such as a rule the product owner confirmed.
   - *What could break?* A change in behaviour that users, callers or deploys depend on: what was true before, what is true now, and each step it needs, such as a migration. Say what must stay true. Mark it the way the history does, for example `BREAKING CHANGE:`, or in plain prose when the history has no marker. If a revert is not enough to undo the change, say how to undo it.
   - *Does it work?* One line of proof, such as a test that fails without the fix, when the PR has one.

   Leave out what only mattered during the review: how to test, where to look closely, and the debate. Keep the outcome of a debate, not the debate. Leave out references that only the PR description uses, such as "step 3 of the transfer journey": they mean nothing in `git log`.
4. **Distil, do not paste.** The forge fills the body with the PR description or the list of commits. Replace it. Write a few lines, wrapped at 72 characters. The PR number links to the rest, but the message must make sense without the forge. Leave the body out when the subject says everything.
5. **Add the tickets.** Take only the tickets that the PR, its branch name, its commits, the task or the user names. Never guess one, and do not ask for one. Put them at the end, after a blank line, one per line, in the form the history uses, or else in the form of the Go project, with no colon:
   - an issue that the PR finishes: `Fixes #12`. The forge closes it on the merge.
   - an issue that the PR only moves forward: `Updates #12`. It stays open.
   - an issue of another repository: `Fixes owner/repo#12`.
   - a ticket in another tracker: its key and its link, for example `Fixes PROJ-123 <url>`.

   When there is no ticket, leave these lines out.
6. **Drop the noise.** Fixups, "address review", "WIP", typo fixes of the branch's own code, merges of the base, and reverts of the branch's own commits are steps, not changes. Keep a commit's text only when it says a real part of the net change that the subject does not cover.
7. **Check it.** Every claim must be true of the diff or the PR: cut each one that you cannot point to. Then ask: would a maintainer have enough here to accept this PR, and to understand it a year later? If not, go back to step 2.

```
Good:
feat(investigate): add the investigate skill

A ticket names the place its author thought of, not the facts around
it. investigate finds those facts before the interview, so the
interview asks only choices.

Bad:
Add investigate skill

* wip
* address review comments
* fix typo
* more fixes
```

## Give it to the user

Show the message in a code block, ready to paste. Then give the command that uses it, if the user wants one, for example on GitHub `gh pr merge <n> --squash --subject "<subject>" --body "<body>"`. The merge is the user's action. Run it only when the user asks for the merge in this conversation.
