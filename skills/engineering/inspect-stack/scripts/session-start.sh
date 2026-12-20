#!/bin/sh
# Session-start hook for inspect-stack: prints the enabled stack of the
# project, its last health check, a note for each check that now fails, and a
# line when new suggestions exist. Reads the hook's JSON (cwd, session_id) on
# stdin. Never fails the session. See ../references/session-start-hook.md.
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || exit 0
command -v python3 >/dev/null 2>&1 || exit 0
python3 "$here/resolve.py" hook --hook-input "$@" || true
exit 0
