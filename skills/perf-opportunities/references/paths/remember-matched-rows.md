# Remember matched rows

Problem: Mark the entries of a table that some rows have hit, read the row number of each hit entry, and list the entries that were never hit.

Search words: outer join, anti-join, hash join

## Versions

- **A**: one byte for each entry
- **B** `sqlite-061`: one bit for each entry
- **C** `polars-054`: the highest bit of the row number itself, tested first and written only on the first hit. Not if row numbers can need their highest bit.
- **D** `polars-054`: the same bit, written at each hit. Not if row numbers can need their highest bit.

## Go straight to

- threads: 1; hits: as many hits as entries, or more, spread evenly: **B** (`sqlite-061`). Gain over A 1.05-1.61x, C 1.55-3.8x, D 1.04-1.35x.
- threads: 1; hits: few entries are hit, or the same few again and again:
  - Compiled for plain x86-64: **A**. Gain over B 0.88-1.33x, C 0.76-1.01x, D 0.82-1.08x. Slower than B in "8,000,000 slots, few slots hit often" (compiled for plain x86-64), C in "8,000,000 slots, few slots hit often" (compiled for plain x86-64), D in "8,000,000 slots, few slots hit often" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **B** (`sqlite-061`). Gain over A 0.99-1.37x, C 0.96-1.33x, D 1.08-1.33x.
- threads: 8; size: 100,000 entries; hits: as many hits as entries, spread evenly, or one entry in 20 is hit: **A**. Gain over B 1.63-3.2x, C 1.05-1.34x.
- threads: 8; size: 8 million entries or more; hits: one entry in 20 is hit: **B** (`sqlite-061`). Gain over A 1.17-1.25x, C 1.45-1.53x.
- threads: 8; size: 100,000 entries; hits: the same few again and again: **C** (`polars-054`). Gain over A 1.35-1.37x, B 2.3-2.4x.
  - If row numbers can need their highest bit: **A**. Gain over B 1.71-1.77x.
- threads: 8; size: 8 million entries or more; hits: as many hits as entries, spread evenly: **C** (`polars-054`). Gain over A 1.05-1.38x, B 0.95-1.22x.
  - If row numbers can need their highest bit: **A**. Gain over B 0.79-1.10x. Slower than B in "50,000,000 slots, eight threads, each hit about once" (compiled with AVX-512).
- threads: 8; size: 8 million entries or more; hits: the same few again and again: **A**. Gain over B 0.95-1.46x, C 1.03-1.31x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `marks-on-rows-with-equal-keys` if many stored rows have the same key, so that a probe marks a whole chain.
- With eight threads and millions of entries, of which the same few are hit again and again, the order of A, B and C changes with the run and the size: keep what is simplest. All of them read a mark first and write it only if it is new.
- C has a branch that is hard to guess while about half of the hits are first ones. Its merit is that it needs no memory beside the table.
- With threads all marks are atomic values: with one bit for each entry a mark is set with an atomic OR.
- The time includes clearing the marks for the next round.
- With eight threads only marking, reading the row numbers and clearing were timed, not the list of the entries that were never hit. D was measured with one thread only.
- While the marks of C or D are set, every other reader of the row numbers must take the highest bit away.
