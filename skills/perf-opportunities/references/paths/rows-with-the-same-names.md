# Rows with the same names

Problem: Read rows of names and values from a text (name:value;name:value) in which most rows have the same names in the same order.

Search words: schema, memcmp, csv, expected order

## Versions

- **A**: every name is looked up in a table of all names, and the list of names so far leads to the next one
- **B**: all names of the row are compared with those of the last row first; if they fit, the row is read again for its values
- **C** `v8-058`: name by name: the next name is compared with the one that stood here in the last row; after the first difference the names are looked up
- **D** `v8-058`: the same with the last four different rows; at a difference the one that fits is taken over
- **E** `simdutf-013`: a row as long as the last one is compared as a whole with a mask that says where names and where digits stand

## Go straight to

- shape: all rows have the same names, or any of the last few names can be missing: **C** (`v8-058`). Gain over A 1.10-1.55x, B 1.57-1.70x, D 1.16-1.20x, E 1.77-2.3x.
- shape: all rows have the same names and each value the same number of digits: **E** (`simdutf-013`). Gain over A 4.4-6.4x, B 3.3-4.4x, C 2.3-3.2x, D 3.0-4.3x.
- shape: two lists of names in turn: **D** (`v8-058`). Gain over A 1.30-1.36x, B 1.31-1.40x, C 1.38-1.42x, E 1.97-2.0x.
- shape: dozens of lists of names at random, a few of them far more often than the others: **A**. Gain over B 1.03-1.08x, C 1.05-1.09x, D 1.10-1.14x, E 1.39-1.48x.
- Anything else: **C** (`v8-058`), the best over all measured cases without special needs. Gain over A 0.92-2.0x.

## Notes

- See the path `fields-of-messages-found-by-name` if the program knows the wanted names in advance.
- E needs an exact test for digits: in ASCII the upper half of the byte is the same for ":" and ";".
- E goes back to the look-up of every name for a row that does not fit. If the lengths of the rows vary, this happens nearly always.
- The values were whole numbers without a sign.
