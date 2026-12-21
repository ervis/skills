# Viewers

What each viewer does for a live review, tested on Linux in December 2026. The default is `tuicr`.

| Viewer | New changes | Keeps the place | Files by folder | Comments for the agent | What you lose |
|---|---|---|---|---|---|
| **tuicr** 0.19.1 | `:e` | See below | Yes | Yes: saved, copied, or read by a script | It does not reload by itself. |
| **lenz-diff-tui** 0.0.25 | `F5` | Yes, in one short test | Yes | No | No comments. It is also an editor: a wrong key can change the agent's file. |
| **lazygit** 0.63.1 | By itself, after about 2 seconds | Not tested | Yes | No | No comments, and no view of the whole branch with the uncommitted work. Its keys stage, discard and commit, and it fetches each 60 seconds, so it writes to the agent's repository. |
| **`git diff` in `less`** | Quit `less`, then Enter | No: it starts at the top | No | No | The place, the file tree and the comments. It needs nothing else, so the script uses it when `tuicr` is not installed. |

A viewer that writes is a risk here, because the agent works in the same tree. The script gives `tuicr` and `less` a temporary copy of the git index, so not even `:stage` in `tuicr` reaches the repository of the agent. `lenz-diff-tui` and `lazygit` have no such protection when you start them by hand in the worktree.

## What `:e` keeps in tuicr

Tested with tuicr 0.19.1: open a file, move, change files on disk, type `:e`.

| Case | Result |
|---|---|
| Changes in other files, new files, or a new commit of the agent | The same file, line and scroll position |
| The line under the cursor changes | The same position, with the new text |
| Lines added above the cursor in the open file | The same file, but **the text moves**: tuicr keeps the row, not the line |
| The open file has no more changes | The next file opens |
| Context that you expanded | **It closes again** |
| A comment that you are writing | Kept. In the comment box, tuicr refuses `:e` |
| A saved comment | Kept, also after a commit. It is not shown when its line is not in the diff any more, but `--comments` still prints it |
| No changes are left | tuicr says "No changes to review", and the old diff stays on the screen |

The third and fifth cases are why the script does not reload by itself. To come back to a line in the open file, type its number, for example `:59`.

## How the script finds changes

It asks git for the changed files each second, or less often when git is slow in a big repository. It needs no file watcher. Ignored files, such as build output, do not count.

The count in the title goes back to zero when `tuicr` reads the index again. On a disk that does not record access times, the script cannot see that, and shows no count.
