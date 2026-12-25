# Values joined to an index list

Problem: Many tables hold a list of positions; for each table the values at its positions times the weights at the same positions are added up.

Search words: pext, neural network, chess

## Versions

- **A**: each table also keeps a copy of the weights in the order of its list. Takes more memory.
- **B** `astcenc-078`: no copy: the weight is fetched by its position like the value
- **C**: as A, the values fetched by a gather instruction. Takes more memory. Needs AVX2.
- **D** `astcenc-078`: as B, weights and values fetched by gather instructions. Needs AVX2.
- **E** `astcenc-078` + `zstd-067`: the values are multiplied by the weights once, then each table only adds up. Not if a set of values is used for one or two tables only.

## Go straight to

- size: up to 4,096 tables: **E** (`astcenc-078` + `zstd-067`). Gain over A 1.25-1.71x, B 1.51-1.60x, C 1.32-1.92x, D 2.2-3.0x.
  - If a set of values is used for one or two tables only:
    - Compiled for plain x86-64: **B** (`astcenc-078`). Gain over A 0.93-1.08x, C 1.07-1.22x, D 1.73-1.85x.
    - Compiled with AVX-512 allowed: **A**. Gain over B 1.08-1.26x, C 1.03-1.09x, D 1.52-1.87x.
      - If memory is tight: **B** (`astcenc-078`). Gain over D 1.41-1.49x.
- size: 32,768 tables: **E** (`astcenc-078` + `zstd-067`). Gain over A 1.34-1.50x, B 1.43-1.44x, C 1.43-1.61x, D 1.89-2.3x.
  - If a set of values is used for one or two tables only: **B** (`astcenc-078`). Gain over A 0.94-1.04x, C 1.00-1.12x, D 1.32-1.58x.
- Anything else: **B** (`astcenc-078`), the best over all measured cases without special needs. Gain over A 0.79-1.08x. Slower than A in "4 tables: ns per entry" (compiled with AVX-512).

## Notes

- See the path `scales-that-are-often-all-equal` if the values belong to a block and its weights are often one number.
- Without the copy a table is also made several times as fast.
- C and D read without a test of the positions: test the lists when they are made. Add the rest of a list that does not fill a vector one by one.
- Not exactly the same result: within rounding for floats, because the gather versions add in another order; the same for whole numbers.
