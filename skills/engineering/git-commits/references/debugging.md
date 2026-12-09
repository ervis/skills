# Git for debugging

Read this when you must find which commit broke something, or why a line is as it is. Each command here only reads the history, except `git bisect`, which checks out other commits. Before a bisect, commit or stash the work, and end it with `git bisect reset`.

## Find the commit that broke something

Use `git bisect`. It does a binary search between a good commit and a bad commit.

```sh
git bisect start
git bisect bad HEAD
git bisect good <known-good-commit>
# git checks out a commit in the middle. Run the test, then mark it:
git bisect good    # or: git bisect bad
# Continue until git names the first bad commit.
git bisect reset   # go back to the branch where you started
```

If one command can tell good from bad, let git run it at each step. The command must exit with 0 for good and 1 to 127 (but not 125) for bad:

```sh
git bisect run <test command>
```

Done when git names the first bad commit and `git bisect reset` returned you to your branch.

## See what changed recently

```sh
git log --oneline -20
git diff HEAD~5..HEAD -- <path>
git log -p --follow -- <path>        # each change of one file, also across renames
```

## Find why a line is as it is

```sh
git blame <path>                     # the last commit that changed each line
git blame -L 40,60 <path>            # only lines 40 to 60
git show <commit>                    # read that commit and its message
```

A blame shows the last change only. If that change only moved or formatted the line, run `git blame <commit>^ -- <path>` to look at the state before it.

## Search the history

```sh
git log --grep="validation" --oneline    # search the commit messages
git log -S "functionName" --oneline      # commits that add or remove this text
git log -G "regex" --oneline             # commits whose diff matches the regex
```
