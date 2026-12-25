# Codes for a picture in parts

Problem: Turn a picture into symbols and write them with a prefix code that fits them.

Search words: huffman, palette, png, entropy

## Versions

- **A**: two walks with all predictions made twice: the first counts, the second writes; one code
- **B** `brotli-067`: the first walk stores each symbol, the second writes the stored ones; one code
- **C** `libjxl-112` + `brotli-067`: symbols of 64 rows are stored, counted and written with a code of their own
- **D** `brotli-012`: the code is made from 16 whole rows, then one walk writes
- **E** `brotli-012`: the code is made from every 43rd sample, then one walk writes
- **F** `brotli-032`: each 64 rows are written with the code of the 64 rows before
- **G** `zstd-010`: one fixed code made from other pictures. Not if the pictures differ from those that the fixed code was made for.

## Go straight to

- use: speed counts: **E** (`brotli-012`). Gain over A 1.37-1.45x, B 0.91-1.13x, C 0.91-1.13x, D 0.98-1.21x, F 1.06-1.10x, G 0.93-0.99x.
- use: the size counts; shape: the content changes from part to part (fewest bits): **C** (`libjxl-112` + `brotli-067`). Gain over A 1.02-1.19x, B 1.02-1.19x, D 1.04-1.20x, E 1.04-1.20x, F 1.11-1.53x, G 1.31-1.61x.
- use: the size counts; shape: the same kind of content everywhere (fewest bits): **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00-1.01x, F 1.02-1.20x, G 1.12-1.20x.

## Notes

- The code of the rows before (`brotli-032`) and the fixed code (`zstd-010`) can give much larger streams where the content changes.
- In D to G each symbol needs a count of at least one, or a symbol that was not counted has no code.
- Not exactly the same result: within the size of the stream: every stream gives the same picture back.
