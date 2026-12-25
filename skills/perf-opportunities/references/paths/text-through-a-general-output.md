# Text through a general output

Problem: Write formatted text to any kind of output: a growing list, a counter, a field of fixed length.

Search words: printf, virtual call, iterator

## Versions

- **A**: the formatter calls a function pointer for each byte
- **B**: the formatter is compiled for each kind of output and hands over byte by byte. Not if the formatter must exist only once in the program, not once for each kind of output.
- **C** `fmt-089`: the same, but an output can take a whole piece; the list appends it with one block copy. Not if the formatter must exist only once in the program, not once for each kind of output.
- **D** `fmt-088`: the formatter writes into one buffer of 256 bytes; a function pointer empties it into the output when it is full

## Go straight to

- use: a list or a field of fixed length; size: names of up to 3 bytes: **B**. Gain over A 1.31-1.81x, C 0.94-1.13x, D 1.08-1.45x.
  - If the formatter must exist only once in the program, not once for each kind of output: **D** (`fmt-088`). Gain over A 0.97-1.49x.
- use: a list or a field of fixed length; size: names of 25 bytes or more: **C** (`fmt-089`). Gain over A 2.9-789x, B 1.24-149x, D 1.21-16x.
  - If the formatter must exist only once in the program, not once for each kind of output: **D** (`fmt-088`). Gain over A 2.4-69x.
- use: the bytes are only counted: **C** (`fmt-089`). Gain over A 8.9-6203x, B 1.00-1.61x, D 5.5-66x.
  - If the formatter must exist only once in the program, not once for each kind of output: **D** (`fmt-088`). Gain over A 1.58-94x.
- Anything else: **D** (`fmt-088`), the best over all measured cases without special needs. Gain over A 0.97-94x.

## Notes

- D must empty its buffer at the end, or the last bytes are missing.
- In C and D an output must not hand over a piece of itself.
- The size of the program was not measured.
