---
name: squash-merge-message
description: Writes the commit message for a squash merge of a pull request into the default branch, from the PR's title, description, commits and diff. Gives a clear subject and a short body that says what changed and why, in the repository's commit style, and drops the noise of the branch commits (fixups, "address review", WIP) instead of a list of them. Shows the message and does not merge. Use it when the user says "squash message", "write the squash commit", "commit message for this PR", "squash and merge", or is about to squash-merge a PR.
---

# Squash Merge Message

If the `simple-english` skill is available, follow it for everything you write for the user.

A squash merge turns the whole PR into one commit on the default branch. Its message is the only record of the PR that stays in `git log`. The branch commits tell how the work went. The squash message tells what the default branch got, and why. Write it for later readers: the log reads the subject, `git blame` needs the problem and the decisions, and a bisect or revert needs the behaviour change.

## Input

The PR: a number, a URL, or the current branch. Get its title, description, commits and diff with whatever can read the forge in this session, or with `git log` and `git diff` against the base branch. If you cannot find the PR, ask the user for it.

## Find the style

Run `git log --format=%B -n 20 <default branch>` and copy what the history does:

- the subject form, for example `feat(scope): subject`, `fix: subject`, or plain text,
- the case of the subject and the length of the lines,
- the PR number suffix, for example `(#34)`, that the forge adds,
- trailers that the project keeps, such as `Co-authored-by:` for other people or `Closes #12`.

If the history has no clear style, use `<type>: <subject>` with the types `feat`, `fix`, `refactor`, `test`, `docs` and `chore`.

## Write the message

1. **Find the net change.** Read the diff against the base, not the commits one by one. The message describes the end state. A thing that was added and then removed on the branch does not exist in the end state, so it is not in the message.
2. **Subject.** One line, in the imperative mood, under 70 characters. Pick the type from the net change. When the PR title fits the style and the diff, keep it.
3. **Body.** 2 to 6 lines, wrapped at 72 characters, in this order: the problem, or what was missing before the change; what the change does about it; each decision that the diff does not explain. Take the problem from the PR description and the linked issue. If the PR says how the fix was confirmed, such as a test that fails without it, add that in one line. Leave the body out when the subject says everything.
4. **Behaviour change.** If the change breaks or changes behaviour that users, callers or deploys depend on, say what was true before and what is true now, and each step it needs, such as a migration or a new setting. Mark it the way the history does, for example `BREAKING CHANGE:` or `!` in conventional commits. Plain prose is enough when the history has no marker.
5. **Drop the noise.** Fixups, "address review", "WIP", typo fixes of the branch's own code, merges of the base, and reverts of the branch's own commits are steps, not changes. Keep a commit's text only when it says a real part of the net change that the subject does not cover.
6. **Check each line against the diff.** Every claim in the message must be true of the diff. Cut each claim that you cannot point to in the diff or the PR.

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
