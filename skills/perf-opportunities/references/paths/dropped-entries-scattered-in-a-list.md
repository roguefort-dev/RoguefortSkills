# Dropped entries scattered in a list

Problem: A list holds live entries and others that are only remembered. When there are too many of the latter, drop the oldest.

Search words: lazy deletion, ghost, purge, compact

## Versions

- **A**: a walk from the old end over live entries to the first remembered one
- **B** `caffeine-006`: remembered entries are also linked in a queue of their own; its first one is dropped
- **C** `tokio-004`: each entry has a rising number of its place; a ring of bits marks the remembered ones and is searched 64 places at a time
- **D** `pebble-012`: the walk goes on where the last one ended, or from an entry before it that has become a remembered one since

## Go straight to

- hits: up to about 5% of the entries are only remembered: **B** (`caffeine-006`). Gain over A 35-12234x, C 1.63-9.0x, D 10-3192x.
- hits: about half of the entries are only remembered: **A**. Gain over B 0.99-1.13x, C 1.12-1.50x, D 0.99-1.06x.
- Anything else: **B** (`caffeine-006`), the best over all measured cases without special needs. Gain over A 0.88-12234x. Slower than A in "200000 entries, half only remembered" (compiled for plain x86-64).

## Notes

- An entry that comes back to life must leave the queue of B and lose its bit in C.
- The ring of C must be longer than the span of numbers in use.
- Not exactly the same result: within what "oldest" means: B drops the entry that has been remembered longest, the others the one that lies nearest to the old end of the list.
