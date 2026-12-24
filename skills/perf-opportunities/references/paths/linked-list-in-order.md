# Linked list in order

Problem: Sort a linked list of records by a number or a name, and leave the records where they are.

## Versions

- **A**: rounds of a merge sort; each walks over the whole list to cut off runs of twice the length
- **B** `git-050`: one record after the other is merged into a small stack of runs, like a carry in a binary counter
- **C** `rocksdb-004`: the addresses are collected in an array, sorted with the stable sort of the library, and linked again
- **D** `highway-006`: number and place are packed in one 64-bit integer; the integers are sorted, then the records linked again
- **E** `highway-006`: the first 8 bytes of the name and the place in one 128-bit integer; equal beginnings are sorted again by the whole name

## Go straight to

- size: about 30 records: **B** (`git-050`). Gain over A 1.12-1.46x, C 1.96-2.4x, D 1.83-2.4x, E 1.52-1.75x.
- size: thousands of records or more; order: almost sorted: **B** (`git-050`). Gain over A 1.63-2.7x, C 1.22-1.50x, D 0.94-1.12x, E 1.16-1.29x.
- size: thousands of records or more; shape: sorted by a number of 32 bits: **D** (`highway-006`). Gain over A 4.5-9.2x, B 2.4-3.2x, C 0.74-1.42x. Slower than C in "3000 items, 20 different keys, in memory order, by number" (compiled with AVX-512).
- size: thousands of records or more; shape: sorted by a name: **E** (`highway-006`). Gain over A 2.1-4.0x, B 1.26-1.62x, C 1.57-2.4x.
- Anything else: **B** (`git-050`), the best over all measured cases without special needs.

## Notes

- See the path `events-listed-nearly-in-time-order` if the list is nearly sorted or made of sorted parts, or the keys are times: versions that look for sorted parts are only measured there.
- C to E need an array for the time of the sort. D works if number and place fit together in one integer.
- All versions keep the order of records with equal keys. E gains little if most names begin with the same 8 bytes.
