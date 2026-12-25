# Least of several cursors

Problem: Walk over several sorted lists together; for each different value, move all cursors that show it.

Search words: leapfrog, k-way merge, merge join, iterator

## Versions

- **A**: one pass over the cursors finds the least value, a second one moves every cursor that shows it
- **B** `skia-019`: the first pass notes the first and the last cursor with the least value; the second runs only between them
- **C**: the first pass notes in a word of bits which cursors show the least value; only those are moved
- **D**: the values at the cursors stand side by side in an array; both passes run over it
- **E** `clickhouse-009`: the cursors stand in a sorted array; a moved one is put back by a shift
- **F**: a binary heap of cursors

## Go straight to

- size: 2 lists: **A**. Gain over B 0.97-2.4x, C 0.94-2.6x, D 0.96-1.09x, E 1.00-1.89x, F 2.0-5.4x.
- size: 8 lists or more; hits: a value is often in several lists: **C**. Gain over A 2.0-3.4x, B 1.58-3.3x, D 1.84-2.5x, E 2.2-9.2x, F 3.0-6.6x.
- size: 8 lists or more; hits: all lists hold the same values: **A**. Gain over B 1.21-1.54x, C 1.25-1.82x, D 0.71-1.39x, E 3.2-18x, F 8.1-14x. Slower than D in "64 lists, all lists equal, ns per output" (compiled with AVX-512).
- size: about 8 lists; hits: a value is rarely in two lists: **E** (`clickhouse-009`). Gain over A 1.33x, B 1.09-1.28x, C 1.10x, D 1.25-1.39x, F 1.31-1.35x.
- size: about 64 lists; hits: a value is rarely in two lists: **F**. Gain over A 3.5x, B 2.4x, C 2.8-2.9x, D 1.65-1.91x, E 1.29-1.35x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 0.72-2.1x. Slower than A in "8 lists, all lists equal, ns per output" (compiled for plain x86-64).

## Notes

- Each list ends with a mark that is larger than every value. The bits of C are enough for as many lists as a word has bits.
- A list may hold a value only once. With repeats, A to D give the value again, E and F join the repeats.
