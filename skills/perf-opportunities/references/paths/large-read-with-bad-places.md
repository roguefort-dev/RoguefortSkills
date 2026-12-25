# Large read with bad places

Problem: A large read fails because some sectors are bad; save all good sectors of the range.

Search words: disk error, salvage, bisection, scrub, retry

## Versions

- **A**: every sector is read again on its own
- **B**: the failed range is halved until a read succeeds or a single bad sector is left; then the whole rest behind it is tried as one piece again
- **C** `tigerbeetle-140`: the same search, but behind that place it goes on with the length it had reached, not with the whole rest; the length doubles after each success
- **D**: a failed range is cut into two halves, and both are treated in the same way

## Go straight to

- hits: one bad sector, or a few scattered ones; use: a failed read takes no longer than a good one (fewest requests): **D**. Gain over A 1.92-15x, B 1.47-2.2x, C 1.14-1.36x.
- hits: a few bad sectors side by side; use: a failed read takes no longer than a good one (fewest requests): **C** (`tigerbeetle-140`). Gain over A 6.9x, B 3.4x, D 1.22x.
- hits: every sector is bad; use: a failed read takes no longer than a good one (fewest requests): **A**. Gain over B 7.0x, C 1.03x, D 1.99x.
- hits: at least one bad sector; use: a failed read takes about 100 times as long as a good one (fewest ms): **A**. Gain over B 4.4-14x, C 1.03-4.6x, D 1.98-4.3x.

## Notes

- See the path `stack-of-halving-search` if the search with halves must do without calls of itself.
- Nothing was timed: requests were counted for 256 sectors, and times were computed with 0.1 ms for a request, 2 us for each sector and 10 ms for a slow failure.
- A sector that failed on its own was not read a second time. Set a limit for all attempts together, so that a dying disk cannot hold up the program.
