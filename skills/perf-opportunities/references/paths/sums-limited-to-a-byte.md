# Sums limited to a byte

Problem: Add a number and limit the result to 0 to 255.

Search words: clamp, saturating, packuswb, residual

## Versions

- **A**: two comparisons, the sum has 32 bits
- **B** `cmsisdsp-031`: maximum with 0, then minimum with 255; the sum has 16 bits
- **C** `ffmpeg-085`: 64 results without a limit, joined by OR; if a high bit shows up, the 64 are done again with limits
- **D** `jpegturbo-021`: a table of 1,024 limited values, the index masked (wrong but harmless outside its range). Goes wrong for some inputs.
- **E** `ffmpeg-068`: a table padded on both sides, the index not masked (reads beside the table outside its range). Goes wrong for some inputs.
- **F**: the same two comparisons, but the sum has 16 bits

## Go straight to

- use: a list, each sum on its own: **B** (`cmsisdsp-031`). Gain over A 0.94-2.6x, C 1.12-4.0x, D 3.8-18x, E 3.6-16x, F 0.93-2.2x.
- use: a chain, each sum starts from the last limited one; shape: small steps, seldom at the limit: **A**. Gain over B 1.23-1.28x, D 1.88-2.3x, E 1.82-2.2x.
- use: a chain, each sum starts from the last limited one; shape: large steps, often at the limit: **B** (`cmsisdsp-031`). Gain over A 2.1-4.4x, D 1.53-1.77x, E 1.48-1.75x.
- Anything else: **B** (`cmsisdsp-031`), the best over all measured cases without special needs. Gain over A 0.78-4.4x. Slower than A in "chain of 4096 sums, small steps" (compiled for plain x86-64).

## Notes

- See the path `sums-under-a-changing-ceiling` if the limit changes while the program runs.
- See the path `float-to-table-index` if a real number is turned into the index of a table.
- See the path `value-limited-in-a-loop` if there is only an upper limit, or the result picks the next load.
- In a chain look at the machine code: the compiler turned max(0).min(255) into branches, so B was written there with the instructions for minimum and maximum.
- C needs the source again for the second pass, so it cannot work in place.
- B, C and F add in 16 bits: inputs above 32,639 would wrap.
- In a list a part of the gain of B over A comes from the narrower sum, as F shows.
