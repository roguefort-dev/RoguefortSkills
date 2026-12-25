# Fields of a tag byte

Problem: Take kind, length and distance out of a tag byte and the bytes behind it, item after item.

Search words: lz77, snappy, decompress, literal

## Versions

- **A**: a branch for each of the four kinds, with its own shifts and masks
- **B** `zstd-067`: one table with 256 entries gives length, upper distance bits and the number of bytes behind the tag
- **C** `zstd-067`: the same, all worked out in 32-bit numbers that are widened at the end
- **D** `snappy-014` + `zstd-067`: the length of a literal is worked out with a shift; the table serves the copies
- **E** `snappy-014` + `zstd-067` + `zstd-085`: the same, and the mask for the bytes behind the tag comes from a shift, not from a table
- **F** `snappy-014` + `zstd-067` + `zstd-085`: the same with the instruction that clears the high bits. Needs BMI2.
- **G** `zstd-067`: the table holds length minus upper distance; one subtraction gives the place of the source and the test for an overlap; the mask comes from a table with four entries
- **H** `zstd-067` + `abseil-041`: the same, but only two bytes are loaded behind the tag
- **I** `zstd-067` + `fmt-021`: the same, and the masks lie in one 64-bit constant that is shifted by the kind
- **J** `zstd-067` + `zstd-085`: the same, and the mask comes from a shift by the kind

## Go straight to

- order: kinds and lengths change in no pattern (text, records, mixed data): **G** (`zstd-067`). Gain over A 1.12-1.44x, B 1.06-1.17x, C 1.07-1.19x, D 1.03-1.17x, E 1.01-1.15x, F 1.00-1.12x, H 0.97-1.08x, I 0.98-1.02x, J 0.96-1.04x.
- order: the same kinds come again and again (long runs, short periods): **A**. Gain over B 1.17-1.39x, C 1.18-1.43x, D 1.16-1.41x, E 1.15-1.35x, F 1.10-1.31x, G 1.51-1.75x, H 1.50-1.73x, I 1.45-1.68x, J 1.44-1.73x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `short-appends-with-several-tests` if the fields are known, and the tests before each copy are what costs.
- B to J read up to four bytes behind every tag, A only behind that of a long literal: the input needs readable bytes behind its end.
- This is the reading of the tags alone. Whether length and distance stay inside the buffers must still be tested.
