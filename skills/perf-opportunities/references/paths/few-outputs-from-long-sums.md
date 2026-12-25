# Few outputs from long sums

Problem: A compute kernel adds long rows of numbers and gives one sum for each row.

Search words: sum over an axis, tree

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a group of 64 lanes for each row; each lane adds a part, one lane adds up the parts
- **B** `ggmlvk-057`: the same with a group of 256 lanes
- **C** `ggmlvk-057`: the same with a group of 1,024 lanes
- **D** `faiss-090`: a first dispatch adds tiles of 256 numbers, one group for each tile; a second one adds the sums of the tiles
- **E** `faiss-090`: the same with tiles of 1,024 numbers
- **F** `faiss-090`: the same with tiles of 4,096 numbers
- **G** `ncnnvk-037`: each dispatch adds eight neighbours into one, until one number is left for each row
- **H** `ncnnvk-037`: the same with numbers that lie far apart and results that overwrite the row
- **I** `ncnnvk-037`: as H, but 64 numbers into one
- **J**: one lane adds a whole row

## Go straight to

- shape: one row: **G** (`ncnnvk-037`). Gain over A 799x, B 209x, C 53x, D 3.5x, E 2.0x, F 1.40x, H 1.31x, I 1.91x.
- shape: about 16 rows: **D** (`faiss-090`). Gain over A 30-58x, B 7.5-14x, C 1.96-3.6x, E 1.06-1.56x, F 1.02-1.41x, G 1.10-1.14x, H 1.14-1.40x, I 0.95-1.89x.
- shape: about 1,000 rows: **C** (`ggmlvk-057`). Gain over A 1.06-1.53x, B 1.01x, D 1.02x, E 1.17-2.1x, F 1.15x, G 1.29x, H 1.30-2.4x, I 1.09x, J 71x.
- Anything else: **H** (`ncnnvk-037`), the best over all measured cases without special needs. Gain over A 0.65-608x. Slower than A in "1024 outputs of 8192 items".

## Notes

- See the path `filter-output-by-a-whole-group` if each sum is one of products with the same weights.
- With tens of thousands of rows of about 1,000 numbers, A to D differ little: take B. One lane for each row (J) was far slower there too.
- H and I need a copy if the input must stay. With floats the order of adding differs, and so do the last bits.
