# Packages chosen with going back

Problem: Choose one version of each needed package so that all wishes hold, newest first, and go back at a dead end.

Search words: dependency resolution, sat, backtracking, conflict, semver

## Versions

- **A**: each decision keeps a copy of the whole state, and going back puts the copy in its place
- **B** `luajit-116`: all state stands in lists that only grow; going back cuts them to their old lengths
- **C** `luajit-116` + `uv-011`: the same, and a package that is rejected again and again is decided before the one that causes it
- **D** `luajit-116` + `uv-011` + `ffmpeg-021` + `curl-014`: the same, and each package first tries the version of the last answer. Not if packages must move to newer versions although the old ones are still allowed.
- **E** `luajit-116` + `uv-011` + `ffmpeg-021` + `curl-014` + `sqlite-086` + `haproxy-038`: the same, but first a test whether the last answer still holds as a whole. Not if packages must move to newer versions although the old ones are still allowed.

## Go straight to

- use: there is no earlier answer; hits: few dead ends: **C** (`luajit-116` + `uv-011`). Gain over A 56-58x, B 1.14-1.28x.
- use: there is no earlier answer; hits: one package is always rejected: **C** (`luajit-116` + `uv-011`). Gain over A 112-138x, B 12-14x.
- use: an earlier answer exists, and the wishes are the same or one is new: **E** (`luajit-116` + `uv-011` + `ffmpeg-021` + `curl-014` + `sqlite-086` + `haproxy-038`). Gain over A 64-1001x, B 1.97-104x, C 1.79-8.8x, D 1.80-9.0x.
  - If packages must move to newer versions although the old ones are still allowed: **C** (`luajit-116` + `uv-011`). Gain over A 35-136x, B 1.08-14x.
- Anything else: **C** (`luajit-116` + `uv-011`), the best over all measured cases without special needs. Gain over A 35-138x.

## Notes

- See the path `field-that-is-a-text-or-a-list` if the choice is between readers of one value.
- See the path `rejected-versions-of-a-package` for the set of rejected versions alone.
- C must allow each pair of packages only one change of place, or the search can go round for ever.
- With few dead ends B and C try the same versions, so the lead of C there does not come from its rule. The rule pays off at dead ends.
- E gives the last answer back as a whole, also packages that nobody needs any more after a wish was dropped.
- Not exactly the same result: within the choice of versions: each answer is complete and allowed, but another order can find another one.
