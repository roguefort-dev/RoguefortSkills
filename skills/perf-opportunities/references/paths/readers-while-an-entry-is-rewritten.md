# Readers while an entry is rewritten

Problem: One thread builds a new value from the old one and stores it, while several threads read that value.

Search words: rcu, copy-on-write, snapshot, publish, single writer

## Versions

- **A**: a read-write lock held by the writer for the whole change
- **B**: the writer builds the new value first and locks the readers out only to put it in place
- **C** `rocksdb-158`: the writer takes a snapshot, builds outside of any lock, and stores only if nothing changed in between
- **D** `duckdb-146`: a counted pointer to the current version; readers take it under a short lock
- **E** `crossbeam-066`: a lock for each reader; the writer takes all of them for the whole change
- **F** `crossbeam-066`: a lock for each reader; the writer takes them only to put the new value in place
- **G** `haproxy-117`: a lock with a third state in which the writer builds while readers still pass
- **H**: a sequence number; readers read the value, then the number again, and start over if it changed. Not if a reader follows pointers or lengths in the value before it can test it.
- **I** `folly-128`: two slots and a number; the writer fills the free slot, readers read the published one and test the number. Not if a reader follows pointers or lengths in the value before it can test it. Takes more memory.

## Go straight to

- use: the mean time of a read counts: **I** (`folly-128`). Gain over A 17-163x, B 13-47x, C 16-56x, D 27-124x, E 1.17-46x, F 1.10-1.68x, G 16-38x, H 0.97-267x.
  - If a reader follows pointers or lengths in the value before it can test it: **F** (`crossbeam-066`). Gain over A 11-103x, B 11-30x, C 13-37x, D 24-89x, E 0.99-29x, G 10-24x.
- use: the longest wait of a reader counts: **I** (`folly-128`). Gain over A 1.32-43x, B 1.32-5.9x, C 1.26-6.5x, D 2.2-14x, E 0.89-102x, F 0.87-4.6x, G 1.01-5.8x, H 0.31-220x. Slower than E in "longest 16 reads, value of 128 bytes, writer never rests" (compiled with AVX-512), F in "longest 16 reads, value of 128 bytes, writer rests" (compiled for plain x86-64), H in "longest 16 reads, value of 128 bytes, writer never rests" (compiled with AVX-512).
  - If a reader follows pointers or lengths in the value before it can test it: **G** (`haproxy-117`). Gain over A 1.09-29x, B 0.84-4.0x, C 0.81-3.8x, D 1.91-9.8x, E 0.88-47x, F 0.69-3.1x. Slower than B in "longest 16 reads, value of 16384 bytes, writer never rests" (compiled with AVX-512), C in "longest 16 reads, value of 16384 bytes, writer never rests" (compiled with AVX-512), E in "longest 16 reads, value of 128 bytes, writer never rests" (compiled with AVX-512), F in "longest 16 reads, value of 16384 bytes, writer never rests" (compiled with AVX-512).
- use: the time of a write counts; size: values of up to some ten KB:
  - Compiled for plain x86-64: **H**. Gain over A 3.0-11x, B 2.5-13x, C 3.2-20x, D 2.5-22x, E 3.7-9.8x, F 1.59-12x, G 1.04-3.1x, I 0.30-4.9x. Slower than I in "write, value of 128 bytes, writer rests" (compiled for plain x86-64).
    - If a reader follows pointers or lengths in the value before it can test it: **G** (`haproxy-117`). Gain over A 0.97-7.4x, B 1.75-6.4x, C 2.4-12x, D 2.2-8.4x, E 2.0-5.3x, F 1.45-4.8x.
  - Compiled with AVX-512 allowed: **I** (`folly-128`). Gain over A 2.7-38x, B 1.25-23x, C 0.95-40x, D 1.48-34x, E 1.73-9.2x, F 0.52-5.2x, G 0.48-5.3x, H 0.56-2.9x. Slower than F in "write, value of 16384 bytes, writer rests" (compiled with AVX-512), G in "write, value of 16384 bytes, writer rests" (compiled with AVX-512), H in "write, value of 16384 bytes, writer never rests" (compiled with AVX-512).
    - If a reader follows pointers or lengths in the value before it can test it: **F** (`crossbeam-066`). Gain over A 1.02-7.3x, B 1.11-4.4x, C 1.73-7.8x, D 0.97-6.5x, E 0.89-3.8x, G 0.87-1.37x. Slower than E in "write, value of 128 bytes, writer never rests" (compiled with AVX-512), G in "write, value of 16384 bytes, writer never rests" (compiled with AVX-512).
- use: the time of a write counts; size: values of hundreds of KB: **H**. Gain over A 1.32-2.6x, B 1.82-4.0x, C 1.52-6.1x, D 1.44-3.0x, E 1.07-2.7x, F 1.94-13x, G 1.46-3.9x, I 0.71-5.6x. Slower than I in "write, value of 524288 bytes, writer rests" (compiled for plain x86-64).
  - If a reader follows pointers or lengths in the value before it can test it: **A**. Gain over B 1.28-1.59x, C 1.15-2.4x, D 1.04-1.21x, E 0.81-1.20x, F 1.10-5.2x, G 1.10-1.53x. Slower than E in "write, value of 524288 bytes, writer rests" (compiled for plain x86-64).
- Anything else: **F** (`crossbeam-066`), the best over all measured cases without special needs. Gain over A 0.19-103x. Slower than A in "write, value of 524288 bytes, writer never rests" (compiled for plain x86-64).

## Notes

- See the path `readers-of-rarely-replaced-data` if the data is replaced seldom.
- See the path `elements-read-from-a-shared-list` if single elements of a list are replaced.
- See the path `a-set-that-grows-while-threads-look` if the value is a set to which ids are added.
- See the path `list-that-only-grows-read-by-all` if entries are only added, and none is changed.
- See the path `change-one-entry-of-a-published-table` if the value is a large table of which a change touches a few entries.
- Not exactly the same result: within the age of the value: a reader sees the old or the new one, never a mixture.
