# Digest over many values

Problem: Keep a digest of a row of values, to see whether two copies of the row are equal.

Search words: hash code, xor, row hash

## Versions

- **A**: all bytes of the row are hashed at each question
- **B** `scylladb-030`: a hash is kept beside each value, and the question hashes these hashes
- **C** `netty-072`: the digest of the whole row is kept, and made again after a change
- **D** `rocksdb-088`: the digest is a sum of the hashes, each mixed with its place; a write subtracts the old hash and adds the new one. Not if somebody may choose the values so that different rows get the same digest.

## Go straight to

- use: the whole row; rate: many questions between two changes: **C** (`netty-072`). Gain over A 30-3304x, B 6.7-81x, D 1.36-1.70x.
- use: the whole row; rate: one value changes before each question: **D** (`rocksdb-088`). Gain over A 2.8-43x, B 1.00-9.2x, C 2.8-43x.
  - If somebody may choose the values so that different rows get the same digest: **B** (`scylladb-030`). Gain over A 1.67-13x, C 1.65-13x.
- use: the whole row; rate: all values change before each question; size: values of 8 bytes: **A**. Gain over B 1.09-1.19x, C 0.96-1.02x, D 0.91-1.14x.
- use: a part of the columns; rate: many questions between two changes: **B** (`scylladb-030`). Gain over A 2.6-269x, C 2.5-267x, D 0.97-1.15x.
- use: a part of the columns; rate: one value changes before each question: **B** (`scylladb-030`). Gain over A 1.13-12x, C 1.12-12x, D 1.13-3.0x.
- use: the whole row; rate: all values change before each question; size: values of 200 bytes or more: **B** (`scylladb-030`). Gain over A 1.07-1.52x, C 1.07-1.51x, D 1.06-1.26x.
- Anything else: **B** (`scylladb-030`), the best over all measured cases without special needs. Gain over A 0.84-437x. Slower than A in "8 values of 8 bytes, all values replaced before each read" (compiled for plain x86-64).

## Notes

- B and D keep 8 bytes for each value, C keeps 8 bytes for each row.
- The digest that C keeps is only for the whole row; for a part of the columns it hashes all bytes like A.
- Not exactly the same result: within the number itself: each version has its own digest, so all copies must use the same version.
