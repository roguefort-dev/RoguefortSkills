# Linked list in order

Problem: Sort a linked list of records by a number, a time or a name, and leave the records where they are; records with equal keys keep their order.

Search words: merge sort, pointer chasing, radix sort

## Versions

- **A**: rounds of a merge sort; each walks over the whole list to cut off runs of twice the length
- **B** `git-050`: one record after the other is merged into a small stack of runs, like a carry in a binary counter
- **C** `git-050`: one walk asks whether the list is in order already; if not, the stack of runs
- **D** `cpython-011` + `git-050`: parts of the list that are already in order (or reversed) are found first and then merged from a stack
- **E** `csound-008`: smoothsort over an array of the addresses
- **F** `rocksdb-004`: the addresses are collected in an array, sorted with the stable sort of the library, and linked again
- **G**: the same, with the number or time copied beside each address
- **H** `highway-006`: key and place in the list are packed in one integer (64 bits for a number of 32 bits, 128 bits for a time); the integers are sorted, then the records linked again
- **I** `highway-006`: the first 8 bytes of the name and the place in one 128-bit integer; equal beginnings are sorted again by the whole name

## Go straight to

- order: random; shape: sorted by a whole number of 32 bits: **H** (`highway-006`). Gain over A 2.5-18x, B 2.1-5.9x, C 2.2-6.0x, D 2.1-5.4x, E 3.9-12x, F 1.40-1.75x, G 1.40-2.0x.
- order: random; shape: sorted by a time; size: about 30 records: **F** (`rocksdb-004`). Gain over A 1.61-1.68x, B 1.43-1.46x, C 1.44-1.47x, D 1.46-1.47x, E 2.3-2.4x, G 1.32-1.33x, H 1.08-1.23x.
- order: random; shape: sorted by a time; size: thousands of records or more: **H** (`highway-006`). Gain over A 3.8-12x, B 2.1-4.4x, C 2.1-4.4x, D 2.1-4.0x, E 3.6-8.9x, F 1.05-1.44x, G 1.13-1.46x.
- order: random; shape: sorted by a name: **I** (`highway-006`). Gain over A 1.44-4.2x, B 1.30-1.92x, C 1.32-1.94x, D 1.26-1.95x, E 2.4-4.3x, F 1.16-1.96x.
- order: random; shape: only about 20 different whole numbers as keys; size: thousands of records or more: **G**. Gain over A 6.8-28x, B 3.1-9.5x, C 3.1-9.5x, D 3.2-8.8x, E 7.3-15x, F 0.96-1.13x, H 1.28-1.58x.
- order: sorted, or two sorted lists one after the other: **D** (`cpython-011` + `git-050`). Gain over A 1.93-44x, B 1.48-15x, C 0.72-7.0x, E 1.69-41x, F 1.15-3.1x, G 0.86-4.1x, H 1.20-9.4x, I 1.56-2.8x. Slower than C in "30 items, sorted, in memory order, by time" (compiled for plain x86-64), G in "300000 items, two lists, scattered, by number" (compiled with AVX-512).
- order: single records or blocks out of place, or reversed; size: up to thousands of records, or nodes that lie in memory in the order of the list: **D** (`cpython-011` + `git-050`). Gain over A 1.38-5.6x, B 0.94-2.1x, C 0.99-2.1x, E 0.90-6.8x, F 1.23-2.9x, G 0.91-2.8x, H 0.94-2.8x, I 1.30-2.3x.
- order: single records a few places late; size: hundreds of thousands of nodes scattered in memory: **E** (`csound-008`). Gain over A 7.9-18x, B 1.73-3.3x, C 1.73-3.3x, D 1.44-3.1x, F 2.4-2.8x, G 1.42-1.58x, H 1.08-1.35x, I 1.39-1.42x.
- order: blocks out of place, or reversed; shape: sorted by a number or a time; size: hundreds of thousands of nodes scattered in memory: **H** (`highway-006`). Gain over A 11-16x, B 1.45-3.0x, C 1.46-3.0x, D 1.51-2.7x, E 1.07-2.9x, F 1.30-2.4x, G 1.03-1.35x.
- order: blocks out of place, or reversed; shape: sorted by a name; size: hundreds of thousands of nodes scattered in memory: **D** (`cpython-011` + `git-050`). Gain over A 5.6-5.8x, B 1.03-1.27x, C 1.04-1.28x, E 1.21-3.5x, F 1.71-2.1x, I 0.94-1.41x.
- Anything else: **D** (`cpython-011` + `git-050`), the best over all measured cases without special needs. Gain over A 1.08-44x.

## Notes

- See the path `runs-of-uneven-length-merged` if the items stand in an array.
- See the path `sort-partly-ordered` if the keys stand in an array.
- See the path `rows-slightly-out-of-order` if new rows arrive in batches and an array must stay sorted.
- E to I need arrays for the time of the sort.
- Smoothsort does not keep the order of equal keys by itself: compare the place in the list as well.
- H works if key and place fit together in one integer. Times must not be negative there, and no version can sort a time that is not a number.
- I gains little if most names begin with the same 8 bytes. In the measured names about 200 beginnings were shared by all.
