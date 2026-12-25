# Bytes as hexadecimal with separators

Problem: Write bytes as hexadecimal digits, with a separator after every g bytes or none; groups are counted from the end.

Search words: nibble, itoa

## Versions

- **A**: two digits are appended for each byte, and each time the loop asks whether a separator follows
- **B**: the same, but the length is worked out first and the output has its size
- **C** `mesen2-010`: own loops for "no separator" and for each group; inside there is no question
- **D** `mesen2-010` + `mesen2-166`: the same, both digits come from a table with 256 pairs
- **E** `fmt-082` + `mesen2-166`: written from the end, so that the groups need no length of the first one; pairs from a table
- **F** `duckstation-230`: 16 bytes at a time become digits by a compare and an addition; separators are put between the groups afterwards
- **G** `mesen2-010` + `mesen2-166` + `duckstation-230`: the vector loop only without separators, else own loops with the table

## Go straight to

- shape: no separator: **F** (`duckstation-230`). Gain over A 2.8-16x, B 2.4-11x, C 2.1-10x, D 1.45-4.9x, E 2.1-12x, G 0.94-1.00x.
- shape: separators; size: about 16 bytes: **E** (`fmt-082` + `mesen2-166`). Gain over A 1.73-1.80x, B 1.55-1.69x, C 1.18-1.73x, D 1.03-1.31x, F 1.14-1.31x, G 1.09-1.43x.
- shape: separators; size: hundreds of bytes or more: **F** (`duckstation-230`). Gain over A 3.5-11x, B 2.6-9.0x, C 2.2-4.2x, D 1.51-2.3x, E 1.16-4.2x, G 1.51-2.4x.
- Anything else: **F** (`duckstation-230`), the best over all measured cases without special needs. Gain over A 1.35-16x.

## Notes

- See the path `random-identifiers-for-each-row` if the bytes are random and made in the same loop.
- See the path `small-table-for-every-byte` if each half byte stands in a byte of its own already, and only the table of digits is left.
- The time of a table depends on the bytes: for secrets take the digits by comparison.
- F and G take the table for the last bytes, F also for the first group: for secrets replace it there too.
