# Skip that may not pay

Problem: A state machine reads a text; in most states only one or two byte values lead on, and a fast search could find the next one.

Search words: dfa, memchr, acceleration, regex, prefilter

## Versions

- **A**: each byte goes through the table of the state machine
- **B** `re2-056`: in each such state a search for the values, 16 or 32 bytes at a time, before the next step
- **C** `re2-056` + `simdutf-022`: the same, but no search in the next 32 bytes after one that gained less than 8 bytes, and in the next 8 bytes after any other
- **D** `memchr-004` + `re2-056`: the same as B, but if the first 32 searches or more gained less than 16 bytes on average, there are no more searches in this text
- **E** `re2-056` + `ripgrep-030`: a search only after 8 steps in the same state

## Go straight to

- use: the search is compiled into the loop: **B** (`re2-056`). Gain over A 1.02-12x, C 1.03-1.47x, D 0.97-2.4x, E 1.05-1.86x.
- use: the search stands behind a call; rate: a stop about every 2 bytes: **A**. Gain over B 1.08-1.15x, C 1.21-1.25x, D 1.01-1.07x, E 1.07-1.18x.
- use: the search stands behind a call; rate: a stop every 6 bytes or more on average: **B** (`re2-056`). Gain over A 1.07-21x, C 0.98-1.39x, D 0.96-2.3x, E 1.04-2.1x.
- Anything else: **B** (`re2-056`), the best over all measured cases without special needs. Gain over A 0.87-21x. Slower than A in "search behind a call, a stop every 2 bytes, 150 B" (compiled with AVX-512).

## Notes

- See the path `machine-with-events` if the question is how to notice a match, a skip or a dead machine after each step.
- The texts had a stop every 2 to 2,000 bytes on average. With the search in the loop B was no slower than A even with one every 2 bytes.
- D never searches again in a text that begins with many stops, even if long runs follow.
- The search in the loop compares 16 bytes at once with SSE2, the one behind a call 32 bytes with AVX2. It is called through a pointer that is set when the program starts.
- C and E were in no case the fastest, in either form.
