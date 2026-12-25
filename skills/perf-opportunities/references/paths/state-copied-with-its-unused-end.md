# State copied with its unused end

Problem: Copy a state that has a small general part in front and a large part for vectors that most states do not use.

Search words: fork, memcpy, snapshot, copy-on-write, prefix sharing

## Versions

- **A**: the whole state is copied
- **B** `mesen2-063`: a flag says whether the vectors are in use; one of two copies of fixed size
- **C** `mesen2-063`: the length in use is worked out from the flag, and a copy of that length is made
- **D**: blocks of 64 bytes are copied in a loop up to the last one in use
- **E** `duckdb-146`: the vectors stand in a block of their own with a count of its users; a copy counts up, and a change makes a block of its own first
- **F** `ffmpeg-215`: a type that has only the general part is copied. Not if the vectors must be copied as well.

## Go straight to

- rate: no state uses the vectors: **F** (`ffmpeg-215`). Gain over A 1.65-13x, B 0.94-3.1x, C 0.88-3.4x, D 1.54-9.1x, E 0.90-1.64x. Slower than C in "a chain of copies, vectors in 0%" (compiled with AVX-512).
  - If the vectors must be copied as well: **E** (`duckdb-146`). Gain over A 1.82-8.2x, B 0.82-1.91x, C 0.97-2.1x, D 1.70-5.5x. Slower than B in "64 states, any order, vectors in 0%" (compiled with AVX-512).
- rate: one state in ten uses them: **B** (`mesen2-063`). Gain over A 1.62-3.6x, C 0.95-1.28x, D 1.76-3.4x, E 1.26-2.3x.
- rate: every state uses them: **A**. Gain over B 0.82-1.01x, C 0.93-1.03x, D 2.3-5.3x, E 2.7-6.3x. Slower than B in "20,000 states in turn, vectors in 100%" (compiled for plain x86-64).
- Anything else: **B** (`mesen2-063`), the best over all measured cases without special needs. Gain over A 0.99-5.0x.

## Notes

- After B, C and D the unused part of the target holds what was there before: every reader must look at the flag first.
- The flag must be set by everything that writes to the vectors.
- Measured with 160 bytes in front and 1,232 in all.
- In E and F the states do not hold the vectors themselves, so they lie closer together. The gain of both over B was larger with 20,000 states than with 64.
- Not exactly the same result: within the unused part, which can hold old values; the part in use is the same.
