# Offsets of texts before a compressor

Problem: Write the offsets of a text column (32 bits each) so that they take little room, and read them back as offsets.

Search words: bit packing, frame of reference, arrow, string column

## Versions

- **A**: the offsets as they are, through a general compressor
- **B** `datafusion-129`: differences (the lengths) through the compressor; sums after reading
- **C**: the lengths, not compressed at all
- **D** `duckdb-070`: offsets in groups of 32, packed with the fewest bits, no compressor
- **E** `duckdb-070`: lengths in groups of 32, packed with the fewest bits, no compressor
- **F** `duckdb-070` + `datafusion-129`: packed lengths through the compressor

## Go straight to

- use: the size counts (fewest bytes): **F** (`duckdb-070` + `datafusion-129`). Gain over A 1.66-1825x, B 1.41-7.6x, C 4.5-1818x, D 1.64-583x, E 1.05-71x.
- use: the time to write counts: **C**. Gain over A 1.09-7.6x, B 4.0-7.4x, D 2.3-2.6x, E 2.3-3.7x, F 2.5-10x.
- use: the time to read counts; shape: most texts are not empty: **A**. Gain over B 21-33x, C 1.62-1.82x, D 5.2-6.3x, E 5.4-6.3x, F 6.5-9.5x.
- use: the time to read counts; shape: most texts are empty: **C**. Gain over A 14-15x, B 11x, D 3.6-3.8x, E 3.4x, F 8.9x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.55-15x. Slower than A in "read, all of 10 bytes" (compiled for plain x86-64).

## Notes

- B, C, E and F store only lengths, so they need a first offset of 0; otherwise store it too.
