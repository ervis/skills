---
name: bundle-text-search
description: The fallback bundle for code navigation in any language - text search with ripgrep, else grep - which marks each result approximate and lists its blind spots (dynamic dispatch, reflection, names built from strings). Load it when inspect-stack binds code navigation to text-search, when no language server is usable in the session, or when a task asks "who calls this", "find the usages", or "where is this used" and only text search is available.
---

# Bundle: text search

If the `simple-english` skill is available, follow it for everything you write for the user.

This is a bundle with one provider: the fallback for code navigation. It applies to each project, in each language, so inspect-stack can bind it when no more exact provider is usable. It holds no promise of its own. `bundle.toml` declares it.

| Capability | Provider | Exactness | How |
|---|---|---|---|
| code navigation | text-search: ripgrep, else grep | approximate | [references/code-navigation-text-search.md](references/code-navigation-text-search.md) |

Each result of this provider is approximate. Say so next to each result, and list the blind spots that apply to the question, so that the reader knows what text search could not see.
