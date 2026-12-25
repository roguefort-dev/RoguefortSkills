# Dot of four floats

Problem: Compute the dot product of vectors of four floats.

Search words: matrix, horizontal sum

## Versions

- **A**: one instruction that does all of it (dpps)
- **B** `jolt-043`: a multiplication, then swap, add, swap, add
- **C**: a multiplication and two horizontal additions
- **D**: the four products and three additions, one after the other
- **E** `cmsisdsp-020`: four rows of a matrix with one vector: four multiplications, then the sums of all four rows by three horizontal additions
- **F** `liquiddsp-069`: the matrix is stored by columns; each number of the vector is spread over a register and multiplied with a column. Needs a storage order of its own.

## Go straight to

- use: many products that do not need each other: **B** (`jolt-043`). Gain over A 1.15-2.7x, C 1.03-1.35x, D 1.00-1.22x.
- use: each product needs the result of the one before: **A**. Gain over B 1.00x, C 1.00-1.01x, D 1.01-1.03x.
- use: a matrix of four rows times a vector: **F** (`liquiddsp-069`). Gain over A 1.28-4.4x, B 1.17-1.62x, C 1.20-1.98x, D 1.11-1.65x, E 1.08-1.35x.
  - If the storage order is given: **E** (`cmsisdsp-020`). Gain over A 1.18-3.3x, B 1.08-1.22x, C 1.11-1.52x, D 1.02-1.23x.
- Anything else: **B** (`jolt-043`), the best over all measured cases without special needs. Gain over A 1.00-2.7x.

## Notes

- See the path `bytes-times-a-full-matrix` if a vector of bytes is multiplied by a matrix of bytes.
- All versions add in the order (1 + 2) + (3 + 4). Another order changes the last digit.
- A needs SSE4.1, C and E need SSE3.
