# Scores of many short lists

Problem: For many short lists of indexes, add up the squares of the values that each list names; the values are in memory.

Search words: sum of squares, transposed, subvector

## Versions

- **A**: one list after the other, one value at a time
- **B**: 8 values of a list are loaded one by one into a register; the values left over are added one at a time. Needs AVX2.
- **C** `pcsx2-194`: the same with a gather instruction in place of the 8 loads. Needs AVX2.
- **D** `cmsisdsp-025` + `embree-052`: 8 single loads; the lists are filled up with valid indexes to a multiple of 8, and a mask clears the extra values. Not if no valid indexes can stand behind the end of a list. Needs AVX2.
- **E** `cmsisdsp-025` + `embree-052` + `pcsx2-194`: the same with a gather instruction. Not if no valid indexes can stand behind the end of a list. Needs AVX2.
- **F** `ppsspp-240` + `pffft-020`: 8 lists side by side, one in each lane of a register; a list that has ended is read on, and a mask clears its values. Not if no valid indexes can stand behind the end of a list. Needs AVX2.
- **G** `ppsspp-240` + `pffft-020` + `embree-045`: the same, but when fewer than 3 lists still have values, each is finished alone. Not if no valid indexes can stand behind the end of a list. Needs AVX2.
- **H** `ppsspp-240` + `pffft-020`: 8 lists side by side, taken in order of their length. Not if no valid indexes can stand behind the end of a list. Needs AVX2.
- **I** `ppsspp-240`: two lists share a register, 4 lanes for each. Not if no valid indexes can stand behind the end of a list. Needs AVX2.
- **J** `ppsspp-240`: the same, with the lists taken in order of their length. Not if no valid indexes can stand behind the end of a list. Needs AVX2.
- **K** `cmsisdsp-025`: one list in 16 lanes, the end cut off with a mask. Needs AVX-512. Not if no valid indexes can stand behind the end of a list.
- **L** `ppsspp-240`: four lists share a register, 4 lanes for each. Needs AVX-512. Not if no valid indexes can stand behind the end of a list.
- **M** `ppsspp-240`: the same, with the lists taken in order of their length. Needs AVX-512. Not if no valid indexes can stand behind the end of a list.

## Go straight to

- size: 4 to 12 values in a list: **I** (`ppsspp-240`). Gain over A 1.76-2.2x, B 1.96-1.98x, C 1.96-2.0x, D 1.17-1.18x, E 1.40-1.56x, F 1.19-1.26x, G 1.70-1.81x, H 1.24-1.32x, J 1.08-1.15x, K 1.22-1.26x, L 1.03-1.34x, M 1.18-1.40x.
  - If no valid indexes can stand behind the end of a list:
    - Compiled for plain x86-64: **C** (`pcsx2-194`). Gain over A 1.11x, B 1.00x.
      - On a processor without AVX2: **A**.
    - Compiled with AVX-512 allowed: **A**. Gain over B 1.13x, C 1.16x.
- size: 8 to 36 values in a list, or anything from 1 to 64: **D** (`cmsisdsp-025` + `embree-052`). Gain over A 1.17-1.58x, B 0.95-1.45x, C 1.14-1.62x, E 1.06-1.32x, F 1.36-1.84x, G 1.59-1.93x, H 1.21-1.72x, I 1.06-1.31x, J 1.00-1.33x, K 1.22-1.66x, L 1.11-2.1x, M 1.06-1.94x.
  - If no valid indexes can stand behind the end of a list: **B**. Gain over A 0.99-1.27x, C 1.02-1.32x.
    - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `short-lists-over-sixteen-values` if all lists take their values from the same 16.
- Gather against single loads depends on the processor: this one has a slow gather. Measure both on yours.
- Where several lists run side by side, each needs valid indexes up to the length of the longest list beside it; otherwise up to a full register. The last index again will do.
- Taking the lists in order of their length was cheap here: the table held them in that order already, and each call asked for a list only once, so a set of bits put them in order. Any other table needs a sort.
- Not exactly the same result: within rounding: the additions run in another order, so only sums of whole numbers are equal to the last bit.
