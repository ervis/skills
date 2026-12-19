---
name: pull-request
description: Writes the description of a pull request, and opens or updates the pull request. The description is the record that a reviewer, human or agent, judges the change from - why it exists, what changes, the big picture, the journeys through the changed code, the blast radius on existing journeys, the proof, and the rollout. Asks for the facts that it is missing, checks each claim against the code, covers the whole diff, records the gaps, and leaves the verdict to the reviewer. Use it when the user says "open a PR", "create the pull request", "write the PR description", "update the PR description", or when the work on a branch is ready for review.
---

# Pull Request

If the `simple-english` skill is available, follow it for everything you write for the user.

You keep the record, and the reviewer judges. The reviewer, a person or an agent, sees only the diff, the commits and the description, and takes each claim of the description as true. Make every claim true, and make the record cover the whole diff. Ask for what is missing. Write down each gap that you see, and let the reviewer decide what it means. Whether the work is good, and whether its journeys and tests are enough, is for the reviewer to judge.

## What you ask for

Others give these facts. Take each one from this session, or from a file that the user names. If one is missing, ask for it. If the user tells you to go on without it, write in the description that it was not given.

| Need | What it must give |
|---|---|
| Intent | Why the work exists and what it must achieve, with its source: an issue, a ticket, or the user. |
| Journeys | Each distinct path through the changed code: one case with its steps, the other cases that follow the same path and why, and the test. |
| Blast radius | Each existing journey that runs through the changed code: what changes for it, or why nothing changes, and the test. |
| Proof | What was run, and its output or a link to the CI run. |

A journey is one distinct path. A different branch or a different outcome (success, refusal, error) is a different journey.

## Your own work

- **The text for the reader:** Why, What changes, and the Risk line, which sums up the blast radius and the gaps.
- **Big picture:** read the code around the change. Where the change fits, how the parts work together, where it lands, and its main idea.
- **Other changes:** a pass over every file of the diff, for what no journey covers.
- **Rollout:** from the diff: migrations, flags, config, the order of the deploy, and how to undo it.
- **The truth of each claim** that you write.

## 1. Check that the branch is ready

1. Find the base branch: `git symbolic-ref refs/remotes/origin/HEAD`, without the `refs/remotes/origin/` prefix. If that fails, use `main` or `master`, whichever exists.
2. If the branch is the base branch, stop. Tell the user to make a work branch first.
3. Run `git status`. If some changes are not committed, show them to the user, and ask what to do.

Done when the branch is not the base branch and no change is uncommitted.

## 2. Gather

1. Read `git diff <base>...HEAD`. The code is the truth. Read `git log <base>..HEAD` as hints, and check each hint against the diff.
2. Collect the four needs. Ask for all the missing ones in one message.
3. Read the code around the change for the big picture and the rollout.
4. Find the owner and the name of the repository, and the SHA of `HEAD`, for the links.
5. Find the tickets: only those named by the branch (for example `PROJ-123-fix-login`), the commits, the existing PR description, the task or the user. Never guess one. When there is none, leave the Tickets section out, and do not ask for one.

If the code does not do what the intent, a journey or a commit message says, stop and tell the user. The user decides what to fix. A description must not explain a problem away.

Done when each need is given, or the user told you to go on without it.

## 3. Write

Fill `pr-template.md`, next to this skill. If the repository has its own pull request template, for example `.github/pull_request_template.md`, follow its sections, and put the facts of this template into them. Put the tickets where that template asks for them, or else at the end.

Write a title of less than 70 characters, in the commit style of the repository. A squash merge uses it as the subject of the commit.

Write the description to a file outside the repository, for example in a temporary folder.

## 4. Check the record

1. **Each location.** Read the file at `HEAD` at that line: `git show HEAD:<path>`. The line must show what the claim says.
2. **The whole diff.** Each changed file, and each changed part of a file, is in a step of a journey or in Other changes. Put each change that you cannot place or explain under Gaps.
3. **Journeys and tests.** Put under Gaps each journey that has no test, and each test of the diff that belongs to no journey.
4. **The form.** No word of your own notes or plans. Each optional section with no content is gone, with its heading. The size limits of the template hold.

Fix your own errors, and check again. Record the gaps of the inputs. Do not fill them.

Done when each check passes.

## 5. Open the pull request

A push and a pull request are outward-facing. Do this step when the user asked to open or update the pull request. Otherwise show the description, and ask.

1. Push the branch: `git push -u origin <branch>`. The links work after the push.
2. With whatever can work with the forge in this session, for example the GitHub CLI `gh`, look for a pull request of the branch.
   - It exists: update its body. On some repositories, `gh pr edit` fails with an error about Projects (classic). Then use the API: `gh api -X PATCH repos/<owner>/<repo>/pulls/<number> -F body=@<file>`.
   - It does not exist: create it against `<base>`, ready for review, unless the user asks for a draft.
3. Read the body back from the forge, and compare it with your file.
4. Tell the user the URL of the pull request.

Done when the body on the forge is the same as your file, and the user has the URL.

When the branch gets new commits, run this skill again, for the new `HEAD`.
