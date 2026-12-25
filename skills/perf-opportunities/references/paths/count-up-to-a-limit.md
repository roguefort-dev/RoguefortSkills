# Count up to a limit

Problem: Count how often a byte occurs in a text, but at most up to a limit; often there is no limit.

Search words: memchr, popcount

## Versions

- **A**: a loop over the bytes; at each hit the counter is compared with the limit
- **B**: the search of the library from hit to hit
- **C** `mesen2-010`: two loops: one without the limit, one with it
- **D** `ppsspp-104`: blocks of 128 bytes are counted without a test, then the limit is tested
- **E** `ppsspp-104`: the same with blocks of 1,024 bytes
- **F**: the whole text is counted in small counters, the result cut to the limit

## Go straight to

- use: no limit: **F**. Gain over A 4.0-213x, B 2.7-334x, C 1.10-20x, D 1.07-1.30x, E 1.02-1.33x.
- hits: a limit of 1,000 in a text of about 100 KB: **E** (`ppsspp-104`). Gain over A 24-68x, B 13-142x, C 28-44x, D 1.02-1.25x, F 0.98-29x.
- size: texts of about 50 bytes; hits: a limit of 3: **F**. Gain over A 3.4-6.2x, B 2.9-10x, C 3.8-6.6x, D 1.10-1.33x, E 1.23-1.44x.
- size: texts of 2,000 bytes or more; hits: a limit of 3: **D** (`ppsspp-104`). Gain over A 0.80-8.5x, B 2.1-4.4x, C 0.94-13x, E 1.71-3.4x, F 2.7-191x. Slower than A in "100 KB, 40% hits, limit 3 (for each text)" (compiled for plain x86-64).
- Anything else: **D** (`ppsspp-104`), the best over all measured cases without special needs. Gain over A 0.80-177x. Slower than A in "100 KB, 40% hits, limit 3 (for each text)" (compiled for plain x86-64).

## Notes

- D, E and F can count past the limit: cut the result, and do not use the place where they stop.
- The small counters of the blocks have 8 bits: empty them at least every 255 bytes.
- A limit of 0 needs a test of its own: A, B and C compare only after a hit and would count everything.
- The search in B is one for text: it needs valid UTF-8 and an ASCII character. For other bytes take a search for bytes.
