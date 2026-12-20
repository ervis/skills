# Provider: run tests with pytest

Provides: run tests. Exactness: exact, for the tests that can run here.

Applies when: the doctor's checks `venv` and `tests` passed in this checkout. The `tests` check ran one small unit test file, with the network made unusable.

## How

Run pytest with the project's environment, from the project root, and leave no files behind:

```
PYTHONDONTWRITEBYTECODE=1 <venv>/bin/python -m pytest -p no:cacheprovider -q -x <test file or test id>
```

- `<venv>` is the value `venv` of bundle-python in the lock (`resolve.py asks --bundle bundle-python` shows it).
- Run the narrowest test that answers the question: one file, or one test (`path::Class::test`).
- Use the project's own way when its docs give one, such as a `make` target or a `tox` environment.

## What it misses

- Tests that need services that are not running: a database, a queue, a browser, the network. They fail or skip; that is not a failure of the code.
- Tests that the project's config excludes by default, such as a marker in `addopts`.

When the `tests` check failed, the lock says why ("can run-tests: no, ..."). Then read the tests, and do not run them.
