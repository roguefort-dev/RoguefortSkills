# Entries with own lifetimes

Problem: Each entry has a lifetime of its own; take it out when it is due, or earlier when it is cancelled.

Search words: ttl, timer wheel, deadline, expire

## Versions

- **A**: a sorted list of due times; a cancelled entry is only marked
- **B**: a heap of due times; a cancelled entry is only marked
- **C** `netty-016` + `varnish-005`: a heap in which each entry knows its place, so that a cancelled one is taken out at once
- **D**: wheels with slots of a second, a minute, an hour and a day, found by division. Not if a due entry must leave within milliseconds.
- **E** `tokio-003` + `soundtouch-007`: the same wheels with powers of two, found by shifts. Not if a due entry must leave within milliseconds.
- **F** `tokio-003`: six wheels of 64 slots from a millisecond up, with a word of bits for each
- **G** `netty-015`: one wheel of 4,096 slots of a second; an entry holds its due second, and those of a later round stay in their slot. Not if a due entry must leave within milliseconds.
- **H** `redis-034`: no order; some places drawn at random are looked at, and more while more than a quarter of them were due. Not if due entries must not stay for minutes and take up memory. Not if a due entry must leave within milliseconds.
- **I** `dotnet-242`: two lists without order: entries due within a minute, and all others
- **J** `onetbb-022`: a skip list by due time; the number of levels of an entry comes from one random number and a bit scan, and a cancelled one is searched and taken out at once

## Go straight to

- size: about 100 entries: **I** (`dotnet-242`). Gain over A 1.13-3.9x, B 0.83-2.9x, C 0.99-1.87x, D 2.0-5.7x, E 1.31-3.5x, F 0.96-1.58x, G 0.96-2.3x, H 0.90-1.27x, J 1.34-3.4x. Slower than B in "100 planned, 0% cancelled" (compiled for plain x86-64).
- size: about 10,000 entries; rate: up to half are cancelled: **G** (`netty-015`). Gain over A 84-92x, B 2.8-2.9x, C 2.0-3.3x, D 1.36-1.63x, E 1.17-1.35x, F 1.21-1.59x, H 1.06-1.40x, I 1.47-2.6x, J 5.2-6.4x.
  - If a due entry must leave within milliseconds: **F** (`tokio-003`). Gain over A 58-69x, B 1.79-2.4x, C 1.67-2.1x, I 1.21-1.63x, J 3.3-5.2x.
- size: a million entries; rate: up to half are cancelled: **I** (`dotnet-242`). Gain over B 6.2-8.6x, C 2.8-3.7x, D 1.10-1.26x, E 0.89-1.15x, F 1.14-1.35x, G 1.84-2.4x, H 1.02-1.06x, J 16-23x. Slower than E in "1000000 planned, 50% cancelled" (compiled for plain x86-64).
- size: about 10,000 entries; rate: nearly all are cancelled: **I** (`dotnet-242`). Gain over A 200-208x, B 6.3-6.5x, C 2.4-2.5x, D 2.1-2.2x, E 1.91-2.1x, F 1.44-1.52x, G 1.15-1.20x, H 1.49-1.61x, J 10-11x.
- size: a million entries; rate: nearly all are cancelled: **H** (`redis-034`). Gain over B 28-30x, C 2.4-3.3x, D 1.54-2.2x, E 1.47-2.1x, F 1.25-1.77x, G 1.59-1.83x, I 1.15-1.28x, J 22-29x.
  - If due entries must not stay for minutes and take up memory: **I** (`dotnet-242`). Gain over B 22-26x, C 1.90-2.9x, D 1.20-1.95x, E 1.15-1.81x, F 0.97-1.54x, G 1.24-1.58x, J 17-25x.
- Anything else: **I** (`dotnet-242`), the best over all measured cases without special needs. Gain over A 1.13-208x.

## Notes

- See the path `events-due-soon` if all events are due within a few places of the clock and none is cancelled.
- See the path `one-timer-for-many-deadlines` if the question is how often a timer of the system is set and fires.
- A and B hold a cancelled entry until it would have been due. If nearly all are cancelled, they hold many times as many entries as the others.
- An entry that is found by a key can also be tested for its due time when it is read; then a late removal only costs memory.
- H always holds some entries that are due, and more of them the more entries are added between two looks at the clock. With a million entries and none cancelled they were a large part of all it held.
- In H the places must be drawn at random, or new entries be put at random places, as a hash table does. If the entries are looked at in turn and new ones go to the end, the turn may never come round, and due entries pile up.
- The wheels of F reach about two years (2^36 milliseconds); keep later entries apart.
- Not exactly the same result: within how late a due entry leaves: D, E and G are up to a second late, H often minutes, the others go at the next look at the clock.
