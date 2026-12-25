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
- **H** `redis-034`: no order; some entries are looked at in turn, and more while many of them were due. Not if a due entry must leave within milliseconds.
- **I** `dotnet-242`: two lists without order: entries due within a minute, and all others

## Go straight to

- size: about 100 entries: **H** (`redis-034`). Gain over A 1.78-4.4x, B 1.35-3.2x, C 1.24-1.83x, D 2.9-6.1x, E 1.91-3.9x, F 1.27-1.72x, G 1.31-2.5x, I 1.05-1.74x.
  - If a due entry must leave within milliseconds: **I** (`dotnet-242`). Gain over A 1.07-4.1x, B 0.81-2.9x, C 0.91-1.71x, F 0.91-1.60x. Slower than B in "100 planned, 0% cancelled" (compiled for plain x86-64).
- size: 10,000 entries or more; rate: up to half are cancelled: **H** (`redis-034`). Gain over A 99-102x, B 3.0-40x, C 2.5-22x, D 1.62-6.7x, E 1.42-6.3x, F 1.45-6.6x, G 1.07-13x, I 1.85-6.2x.
  - If a due entry must leave within milliseconds: **F** (`tokio-003`). Gain over A 57-70x, B 1.73-9.4x, C 1.75-3.8x, I 0.88-1.69x. Slower than I in "1000000 planned, 50% cancelled" (compiled with AVX-512).
- size: 10,000 entries or more; rate: nearly all are cancelled:
  - Compiled for plain x86-64: **I** (`dotnet-242`). Gain over A 207x, B 6.4-23x, C 2.4-2.8x, D 1.86-2.1x, E 1.74-1.94x, F 1.46-1.50x, G 1.14-1.58x, H 0.80-1.10x. Slower than H in "1000000 planned, 99% cancelled" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **H** (`redis-034`). Gain over A 189x, B 6.0-30x, C 2.3-3.6x, D 1.95-2.4x, E 1.81-2.2x, F 1.36-1.87x, G 1.09-1.99x, I 0.95-1.28x.
    - If a due entry must leave within milliseconds: **I** (`dotnet-242`). Gain over A 199x, B 6.3-23x, C 2.4-2.8x, F 1.43-1.46x.
- Anything else: **I** (`dotnet-242`), the best over all measured cases without special needs. Gain over A 1.07-207x.

## Notes

- See the path `events-due-soon` if all events are due within a few places of the clock and none is cancelled.
- See the path `one-timer-for-many-deadlines` if the question is how often a timer of the system is set and fires.
- An entry that is found by a key can also be tested for its due time when it is read; then a late removal only costs memory.
- The wheels of F reach about two years (2^36 milliseconds); keep later entries apart.
- Not exactly the same result: within how late a due entry leaves: D, E and G are up to a second late, H up to some seconds, the others go at the next look at the clock.
