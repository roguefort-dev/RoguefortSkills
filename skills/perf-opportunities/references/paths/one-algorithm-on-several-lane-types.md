# One algorithm on several lane types

Problem: Is any byte of a block at most a given small limit? The search must run on processors with and without vectors.

## Versions

- **A**: a loop over the bytes
- **B** `postgresql-127`: one search over a small interface of lanes; here the lanes are eight bytes in an integer
- **C** `postgresql-127`: the same search, with 16 lanes in a vector

## Go straight to

- size: any; hits: no byte fits, or only one far into the block: **C** (`postgresql-127`). Gain over A 3.4-10x, B 1.48-2.5x.

## Notes

- See the path `smallest-signed-byte-without-its-instruction` if one instruction is missing on older processors.
- See the path `first-place-of-a-byte-without-a-mask-instruction` if the place of the byte is needed.
- The trick with eight bytes in an integer holds for limits below 127; for others use the loop.
