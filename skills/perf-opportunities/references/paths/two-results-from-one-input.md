# Two results from one input

Problem: Compute two arrays of bytes from one array of 32-bit numbers and put both, one behind the other, into one buffer.

Search words: single pass, narrow, varint, stream vbyte

## Versions

- **A**: each result goes into a new buffer of its own; then both are copied into a third one
- **B** `haproxy-070` + `highway-035`: two loops, each writes straight into its part of the final buffer
- **C** `highway-035` + `haproxy-070`: the same two loops, taking turns on pieces of 2,048 numbers
- **D** `sqlite-014` + `ffmpeg-187`: one loop reads each number once and writes both results into the final buffer
- **E**: one loop by hand: 32 numbers are packed into 16-bit lanes, both results are computed there and packed into bytes. Needs AVX2. Not if a number can be 32,768 or more in size.

## Go straight to

- size: 32 numbers to 4 million: **E**. Gain over A 2.1-11x, B 1.32-8.3x, C 0.92-8.4x, D 1.04-8.1x.
  - On a processor without AVX2: **D** (`sqlite-014` + `ffmpeg-187`). Gain over A 1.14-3.3x, B 0.96-1.03x, C 1.01-1.07x.

## Notes

- See the path `two-jobs-with-many-running-values` if the loops keep many running values.
- See the path `list-between-two-loops` if the second loop reads what the first one wrote.
- E works on groups of 32 numbers; let D do the rest.
- With 4 million numbers and AVX-512 allowed, C was as fast as E.
- A asks for three new buffers in each call, and that belongs to its time.
