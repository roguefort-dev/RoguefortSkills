# Library and user state

Problem: A library keeps a part of its own for each connection, and the user of the library a second part.

Search words: intrusive, colocation, embedded

## Versions

- **A**: two blocks of memory; the part of the library holds a pointer to the part of the user
- **B** `redis-060`: one block; the part of the user begins at a fixed distance
- **C** `sqlite-069`: one block, but the part of the library still holds the pointer
- **D** `curl-015`: the user keeps an array of his own, indexed by the number of the connection. Not if the connections have no small numbers that are used again.

## Go straight to

- use: both parts are visited: **D** (`curl-015`). Gain over A 1.09-2.9x, B 0.82-1.76x, C 1.00-2.1x. Slower than B in "200 connections, user 256 bytes, ns per chained visit" (compiled for plain x86-64).
  - If the connections have no small numbers that are used again: **B** (`redis-060`). Gain over A 1.08-2.0x, C 0.95-1.40x.
- use: connections close and open: **C** (`sqlite-069`). Gain over A 1.66-2.1x, B 0.98-1.12x, D 0.88-1.06x. Slower than D in "200 connections, user 32 bytes, ns per close and open" (compiled for plain x86-64).
- Anything else: **B** (`redis-060`), the best over all measured cases without special needs. Gain over A 1.08-2.0x.

## Notes

- B and C must know the size of the user's part when the connection opens. In D the array moves when it grows, so nobody may keep a pointer into it.
