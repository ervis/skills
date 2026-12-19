---
name: pull-request
description: Opens a pull request for a branch, or updates the one that exists, with a description that lets a reviewer judge the change from the diff, the commits and the description alone. The description has why the change exists, what changes before and after, the risk, what is left out on purpose, the rules that the change must meet with the tests that prove them, the decisions, a code walkthrough told as a story with the invariants and assumptions at each stop, the rollout, and the checks. Each claim has a permalink that the skill checks. Works from the diff, the commits, the linked issue and the user, with no planning files. Use it when the user says "open a PR", "create the pull request", "write the PR description", "update the PR description", or when the work on a branch is ready for review.
---

# Pull Request

If the `simple-english` skill is available, follow it for everything you write for the user.

The diff shows what changed. The description tells the reviewer why, and how to check it. The reviewer sees only the diff, the commits and the description, so the description must be complete alone. The reviewer can be a person or an agent.

## Input

- **The branch.** The current branch, unless the user names another.
- **The intent.** The linked issue or ticket, what the user said in this conversation, and the notes the user points to.

## 1. Check that the branch is ready

1. Find the base branch: `git symbolic-ref refs/remotes/origin/HEAD`, without the `refs/remotes/origin/` prefix. If that fails, use `main` or `master`, whichever exists.
2. If the branch is the base branch, stop. Tell the user to make a work branch first, with the `git-commits` skill if it is available.
3. Run `git status`. If some changes are not committed, show them to the user, and ask what to do.

Done when the branch is not the base branch and no change is uncommitted.

## 2. Collect the facts

1. Read `git diff <base>...HEAD`. The code is the truth. Also read `git log <base>..HEAD --stat`. The commit messages tell what each commit must do, but trust them only after you check them against the diff.
2. Read the linked issue. If a pull request exists, read its description and review threads.
3. Find the facts for each section of `pr-template.md`:
   - **Intent:** why the work exists. If the issue, the commits and the conversation do not say, ask the user. Do not make up a reason.
   - **Before and after:** the behaviour before the change and after it, in plain words.
   - **Not in this PR:** what the work leaves out on purpose, and similar problems that it does not fix. Take them from the issue, the conversation and the code around the change.
   - **Rules:** each behaviour that the change adds or changes, from the issue and from the tests in the diff, and the test that proves each one.
   - **Decisions:** for each new pattern in the diff, search the codebase for an existing way to do the same thing. When the code does not show why a new way was needed, ask the user.
   - **Invariants and assumptions:** read the callers and the data around each changed place, and find the rules that it must keep and what it takes as true without a check.
   - **Facts from people:** what the change depends on that no code shows. Take them from the issue or the user.
   - **Rollout:** migrations, flags, config, the order of the deploy, and how to undo it.
   - **Risk:** how likely and how costly a break is, and where. Base it on the invariants, the callers and the rollout that you found.
4. Find the owner and the name of the repository, and the SHA of `HEAD`. The code links need them.

Stop and ask the user before you continue, in these cases:

- The code does not do what a commit message or the issue says.
- The diff changes an existing test, and nothing explains the change of the contract.

Tell the user what you found. The user decides how to fix it. A description must not explain a problem away.

Done when each section has its facts or is known to have none, and the user resolved each case above.

## 3. Write the description

Fill `pr-template.md`, next to this skill. Replace each comment with its content, as the comment tells. If the repository has its own pull request template, for example `.github/pull_request_template.md`, follow its sections, and put the facts of this template into them.

Write a title of less than 70 characters, in the commit style of the repository. A squash merge uses it as the subject of the commit.

Write the description to a file outside the repository, for example in a temporary folder, so git does not see it.

## 4. Check the description

A reviewer, and more so an agent reviewer, trusts each link and each claim. Check them before anyone sees them:

1. For each code link, read the file at `HEAD` at that line: `git show HEAD:<path>`. The line must show what the claim says.
2. Each rule R has a test link or "Not tested" with a reason. Each rule appears in at least one stop, or its code is clear from the story.
3. Each changed existing test in the diff is in "Existing tests that changed".
4. No word of your own notes or plans is in the description.
5. Each optional section with no content is gone, with its heading. Each other section is there.
6. Each item of "Not in this PR" is really absent from the diff. The **Risk** line names the stops that hold the risky code.
7. The description keeps the size limits of the template.

Fix each problem, and check again.

Done when each check passes.

## 5. Open the pull request

A push and a pull request are outward-facing. Do this step when the user asked to open or update the pull request. Otherwise show the description, and ask.

1. Push the branch: `git push -u origin <branch>`. The code links work after the push.
2. With whatever can work with the forge in this session, for example the GitHub CLI `gh`, look for a pull request of the branch.
   - It exists: update its body. On some repositories, `gh pr edit` fails with an error about Projects (classic). Then use the API: `gh api -X PATCH repos/<owner>/<repo>/pulls/<number> -F body=@<file>`.
   - It does not exist: create it against `<base>`, ready for review, unless the user asks for a draft.
3. Read the body back from the forge, and compare it with your file.
4. Tell the user the URL of the pull request.

Done when the body on the forge is the same as your file, and the user has the URL.

When the branch gets new commits, run this skill again. It makes new code links for the new `HEAD`.
