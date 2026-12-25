# Filled slots in table order

Problem: Go through all filled slots of a hash table; one control byte for each slot tells whether it is filled.

Search words: iterate, movemask, swiss table

## Versions

- **A**: for each entry a function goes on from the last position and tests one control byte after the other
- **B**: the same function tests the next byte, and only behind an empty slot the 8 bytes of a group at once
- **C**: each call loads the 8 bytes of the group and cuts off those already done
- **D** `croaring-031`: the mask of the current group of 16 is kept between the calls; each call takes its lowest bit. Not if slots can be filled or emptied between two calls of the same walk.
- **E** `hashbrown-034`: the table runs the loop itself and calls the body; byte by byte. Not if the caller asks for one entry at a time.
- **F** `hashbrown-034`: the same with a mask for each group of 16. Not if the caller asks for one entry at a time.
- **G** `hashbrown-034`: the same with groups of 8; a full group goes without the mask. Not if the caller asks for one entry at a time.
- **H** `hashbrown-034` + `croaring-034`: for each 8 bits of the mask a table with 256 rows gives the positions. Not if the caller asks for one entry at a time.
- **I** `mgba-228` + `hashbrown-034`: a list of the numbers of all filled slots was made after the last change. Not if the table changes between two walks. Not if the caller asks for one entry at a time.

## Go straight to

- hits: up to about 60% of the slots are filled: **I** (`mgba-228` + `hashbrown-034`). Gain over A 7.1-28x, B 5.6-17x, C 4.9-17x, D 2.4-11x, E 6.0-30x, F 1.79-11x, G 2.2-10x, H 2.0-11x.
  - If the table changes between two walks: **F** (`hashbrown-034`). Gain over A 2.5-6.9x, B 1.32-4.9x, C 1.30-3.9x, D 0.95-2.1x, E 2.6-6.7x, G 0.89-1.49x, H 1.01-1.52x. Slower than G in "2097152 slots, 1% filled" (compiled with AVX-512).
    - If the caller asks for one entry at a time: **D** (`croaring-031`). Gain over A 2.5-5.6x, B 1.39-2.6x, C 1.37-2.4x.
      - If slots can be filled or emptied between two calls of the same walk: **C**. Gain over A 1.40-2.4x, B 0.99-1.36x.
- hits: about 87% or more are filled: **I** (`mgba-228` + `hashbrown-034`). Gain over A 2.9-5.1x, B 3.3-5.2x, C 6.1-6.9x, D 2.9-3.8x, E 1.03-2.5x, F 1.43-2.3x, G 0.96-2.3x, H 1.48-2.4x.
  - If the table changes between two walks: **G** (`hashbrown-034`). Gain over A 2.2-3.9x, B 2.3-3.9x, C 2.9-7.0x, D 1.50-3.6x, E 1.06-1.32x, F 0.94-1.74x, H 0.95-1.72x.
    - If the caller asks for one entry at a time: **D** (`croaring-031`). Gain over A 0.97-1.53x, B 1.11-1.54x, C 1.68-2.3x.
      - If slots can be filled or emptied between two calls of the same walk: **A**. Gain over B 1.00-1.17x, C 1.20-2.4x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.86-2.5x. Slower than A in "2097152 slots, 100% filled" (compiled with AVX-512).

## Notes

- See the path `slots-of-a-page-handed-out` if the marked slots are handed out one at a time.
- The versions with groups need control bytes up to a multiple of the group size.
- The time to make the list of I is not in its figures. It pays only if several walks follow one change.
