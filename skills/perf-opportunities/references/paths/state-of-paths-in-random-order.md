# State of paths in random order

Problem: Move many paths on by one step each: a list of numbers says which paths, and the step reads and changes a few values of each.

Search words: aos, soa, wavefront, transpose, cache line

## Versions

- **A**: one array for each value
- **B** `sqlite-059`: one record for each path with the values of the step: 32 bytes for six wide ones, 16 bytes for four small ones
- **C**: one record of 128 bytes with everything that is known about the path
- **D** `box2d-046` + `sqlite-059`: eight records of 32 bytes are read and turned into one vector for each value, and turned back after the step. Needs AVX2. Not if a path can stand twice in the list.
- **E** `flycast-128`: four small values are packed into one word of 32 bits. Not exact.

## Go straight to

- shape: six values that need all their digits; order: any, or rising with gaps; size: thousands of paths: **B** (`sqlite-059`). Gain over A 1.87-2.5x, C 1.04-1.13x, D 0.91-0.97x.
- shape: six values that need all their digits; order: any, or rising with gaps; size: a million paths: **D** (`box2d-046` + `sqlite-059`). Gain over A 1.19-2.8x, B 1.13-1.29x, C 1.23-1.89x.
  - On a processor without AVX2: **B** (`sqlite-059`). Gain over A 0.93-2.4x, C 1.09-1.46x.
- shape: six values that need all their digits; order: all paths, one after the other: **A**. Gain over B 1.92-7.7x, C 2.7-22x.
- shape: four small values, such as a weight and counters; order: any; size: thousands of paths: **B** (`sqlite-059`). Gain over A 1.07-1.17x, E 1.25-1.40x.
- shape: four small values, such as a weight and counters; order: rising with gaps; size: thousands of paths: **A**. Gain over B 0.99-1.00x, E 1.22-1.24x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- D works on groups of eight. The lists here had no rest; a rest needs a loop of its own.
- No advice for four small values of a million paths: the times changed too much between six runs, and the reason was not found. In any order E took from half to twice the time of B, while B was always faster than A. With rising lists E was the fastest or within 6% of it, and A and B changed places.
- E keeps 12 bits for a weight from 0 to 1, 8 bits for the counter and 6 for each small number. Only the weight is rounded, and its error grows with every step. A value that needs more bits spoils its neighbour.
- With six values, a million paths and rising lists A and B change places between runs, too.
- Not exactly the same result: within the rounding of the weight in E, see the notes; the others give the same.
