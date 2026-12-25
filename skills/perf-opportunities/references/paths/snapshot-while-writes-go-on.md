# Snapshot while writes go on

Problem: Save the state that a large table has at one moment while the thread that owns it goes on writing.

Search words: fork, copy-on-write, versioning

## Versions

- **A**: the whole table is copied first, and the copy is saved
- **B** `dragonfly-091`: each bucket has a number that tells if it is saved; a write saves its bucket first if it is not. Not if the buckets must be saved in their order. Not if a write may never wait for the output.
- **C** `duckdb-146`: the snapshot shares pages of 16 buckets with the table, and a write to a shared page copies it first
- **D** `duckdb-146`: the same, but single buckets are shared
- **E** `kafka-119`: a write puts the old value of its entry into a hash map, where the saving thread looks for it

## Go straight to

- use: time for all; size: a table of 2 MB: **B** (`dragonfly-091`). Gain over A 2.0-6.5x, C 1.07-1.60x, D 1.63-3.1x, E 1.93-5.4x.
  - If the buckets must be saved in their order: **C** (`duckdb-146`). Gain over A 1.84-4.1x, D 1.12-2.1x, E 1.22-4.3x.
- use: time for all; size: a table of 117 MB; rate: one write for 8 buckets saved, or 9 in 10 writes go to a hundredth of the buckets: **B** (`dragonfly-091`). Gain over A 1.89-3.6x, C 2.5-2.7x, D 2.9-4.1x, E 1.56-1.96x.
  - If the buckets must be saved in their order: **E** (`kafka-119`). Gain over A 0.99-2.3x, C 1.27-1.68x, D 1.80-2.1x.
- use: longest pause of the writes: **B** (`dragonfly-091`). Gain over A 269-6389x, C 2.5-58x, D 16-946x, E 20-3211x.
  - If the buckets must be saved in their order: **C** (`duckdb-146`). Gain over A 46-639x, D 3.2-16x, E 3.7-110x.
- use: extra memory at its peak (fewest MB): **B** (`dragonfly-091`). Gain over A 56x, C 44-56x, D 7.7-58x, E 4.6-38x.
  - If the buckets must be saved in their order: **E** (`kafka-119`). Gain over A 1.49-12x, C 1.50-11x, D 1.37-3.1x.
- use: time for all; size: a table of 117 MB; rate: one to eight writes for each bucket saved, to any bucket: **B** (`dragonfly-091`). Gain over A 0.92-1.73x, C 1.26-2.1x, D 3.9-4.9x, E 2.4-5.5x.
  - If the buckets must be saved in their order: **A**. Gain over C 1.06-1.81x, D 2.6-4.8x, E 1.41-6.0x.
- Anything else: **C** (`duckdb-146`), the best over all measured cases without special needs. Gain over A 0.55-639x. Slower than A in "524288 buckets, 8 writes per 8 saved, time per bucket" (compiled with AVX-512).

## Notes

- In B every saved bucket carries its place, since changed ones come out early.
- The addresses and counts of users of C and D are not in the extra memory: 8 bytes for each page or bucket in both tables, and 16 in the page.
- The time of A for the table of 117 MB was in some runs nearly twice that of others, since its copy asks the system for new memory each time. In its fast runs A took less time than C there.
- Moves of entries between buckets must save all buckets concerned first. This was not measured: all writes changed a value in its place.
- The epoch of E is one byte here. All epochs must be cleared before it comes round, or old changes look new and their old values are missing.
