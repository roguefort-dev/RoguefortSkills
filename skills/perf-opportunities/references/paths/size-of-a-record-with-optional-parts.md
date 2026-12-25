# Size of a record with optional parts

Problem: Step from record to record when flags in each record say which optional parts follow: find the size of each record.

Search words: popcount, wasm

## Versions

- **A**: a list of the parts that are there is made, and their sizes are added
- **B**: a view of each part is made, empty if the part is missing, and the lengths are added; nothing is allocated
- **C** `harfbuzz-096` + `pebble-106`: without flags the constant size is returned at once; else a formula from the flags
- **D** `harfbuzz-096`: the formula alone: the flag bits are shifted into place and give the number of lists, without a branch
- **E** `harfbuzz-096`: the flag bits choose the number of lists from a small table

## Go straight to

- rate: optional parts in at most 1 of 20 records: **B**. Gain over A 1.08-2.9x, C 0.97-1.23x, D 2.1-3.3x, E 2.5-3.7x.
- rate: optional parts in half of the records: **D** (`harfbuzz-096`). Gain over A 3.5-8.3x, B 0.93-1.75x, C 0.94-1.51x, E 0.99-1.27x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.08-5.7x.

## Notes

- The formula repeats what is known about the format: test it against the version that builds the parts.
- Multiply in a wide type if the number of entries comes from a file, and test the next position against the end of the data. The views of A and B do that test as they are made; the formulas do not.
