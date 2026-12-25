# Newest symbol to the front

Problem: A move-to-front list of up to 256 symbols.

Search words: permutation, bzip2, mtf

## Versions

- **A**: entries moved back one by one
- **B** `croaring-009`: one block move
- **C**: overlapping blocks of 16, from the end
- **D** `meshopt-072`: the first 16 places in a register, turned by a shuffle. Needs AVX2.

## Go straight to

- size: any: **D** (`meshopt-072`). Gain over A 2.2-8.6x, B 1.14-12x, C 1.54-9.0x.
  - On a processor without AVX2: **B** (`croaring-009`). Gain over A 0.75-3.3x, C 0.78-1.56x. Slower than A in "places 0 to 3: ns per symbol" (compiled for plain x86-64), C in "places 0 to 3: ns per symbol" (compiled for plain x86-64).

## Notes

- For byte symbols in long streams; a short list of recent items in an application gains nothing.
- D needs room for 16 entries, also if the list is shorter.
