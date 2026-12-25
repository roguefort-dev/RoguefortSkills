# Purge with pinned entries

Problem: After each step drop the oldest entries of a cache until it is at its limit; entries that are held by somebody cannot be dropped.

Search words: eviction, lru, linked list

## Versions

- **A**: the list is walked from the oldest entry, and held entries are passed over
- **B** `ppsspp-022`: the held entries are counted; if all entries are held the purge ends at once, else as A
- **C** `memcached-060`: the walk looks at 50 entries at most. Not if the cache must not stay above its limit while entries could be dropped.
- **D** `memcached-061`: an entry leaves the list when it is taken and comes back to the end when it is let go, so the list holds only entries that can be dropped

## Go straight to

- hits: nothing is held for long: **D** (`memcached-061`). Gain over A 1.09-1.14x, B 1.12-1.36x, C 1.11-1.14x.
- hits: half of the entries or more are held: **D** (`memcached-061`). Gain over A 4.4-2544x, B 4.4-2541x, C 4.4-9.1x.
- hits: all entries are held, and nothing changes between two purges: **B** (`ppsspp-022`). Gain over A 65-12438x, C 29x, D 1.10x.
- Anything else: **D** (`memcached-061`), the best over all measured cases without special needs. Gain over A 1.09-11340x.

## Notes

- See the path `oldest-unused-cache-entry` if one new entry needs room at once, and the code looks at every entry for the oldest free one.
- C stays above the limit when more held entries than it looks at stand at the front, and the cache then grows with each step. Give the excess a limit of its own, or move held entries out of the way.
- D drops the same entries in the same order as A only if an entry that is let go counts as the newest.
- The held entries need another owner that knows them, because the list no longer does.
- Not exactly the same result: within the entries by which C can stay above the limit; the others drop the same entries.
