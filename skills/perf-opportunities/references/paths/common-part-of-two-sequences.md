# Common part of two sequences

Problem: Find the longest common part of two sequences (the pairs that a comparison of two texts shows as unchanged).

## Versions

- **A**: a table with a cell of 16 bytes for each pair of places, filled by a function that calls itself
- **B**: the same table, filled in two loops
- **C**: cells of 4 bytes (length and flag in one word), filled in two loops
- **D** `simdjson-005`: cells of 4 bytes; a stack of its own holds the open cells, so only cells that are asked for are filled
- **E**: two rows of lengths, and one bit for each cell that tells the way
- **F** `datafusion-085`: each row of the table is a row of bits that tell where the length grows; 64 cells with a few operations and one addition
- **G**: equal beginnings and equal ends cut off first, then the table with cells of 4 bytes for the rest

## Go straight to

- size: about 60 elements; shape: nearly equal: **G**. Gain over A 12-46x, B 7.6-34x, C 4.0-5.4x, D 11-22x, E 5.7-6.8x, F 2.8-3.6x.
- size: about 60 elements; shape: not related: **F** (`datafusion-085`). Gain over A 12-19x, B 2.4-9.9x, C 1.06-1.19x, D 6.8-13x, E 1.71-1.83x, G 1.12-1.22x.
- size: hundreds of elements or more: **F** (`datafusion-085`). Gain over A 71-152x, B 29-70x, C 13-36x, D 32-210x, E 11-28x, G 8.9-37x.
- Anything else: **F** (`datafusion-085`), the best over all measured cases without special needs.

## Notes

- A calls itself as deep as both sequences together are long: long inputs overflow the stack.
- E needs one bit for each cell, F up to two (one row for each different element as well), C, D and G 4 bytes, A and B 16.
- Cutting off equal ends (G) can stand in front of F too; it costs one short walk.
- F first gives each different element a number through a hash map and makes a row of bits for it.
- Not exactly the same result: within the choice of pairs: the common part is always equally long, but other equal elements may be paired.
