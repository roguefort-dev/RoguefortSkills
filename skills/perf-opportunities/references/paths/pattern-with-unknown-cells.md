# Pattern with unknown cells

Problem: Compare a pattern of up to 64 cells, each 0, 1 or unknown, with every entry of a list; the first entry with the fewest wrong cells wins, if they are not more than a limit.

Search words: hamming distance, ternary, marker, xor, three-valued

## Versions

- **A**: cell by cell
- **B**: cell by cell, and an entry is left as soon as it cannot win any more
- **C**: one byte for each cell; all 64 are compared in 16 lanes without a branch
- **D** `opencv-137` + `liquiddsp-035`: a word with the values and a word with a 1 for each known cell; the wrong cells are the set bits of (value XOR entry) AND known
- **E** `opencv-137` + `liquiddsp-035`: the same, but a first loop finds only the smallest count, and a second one the first entry that has it
- **F** `opencv-137` + `liquiddsp-035` + `dolphin-099`: as D, but the whole loop is compiled for processors with an instruction that counts bits, and chosen by one test at run time

## Go straight to

- size: any:
  - Compiled for plain x86-64: **F** (`opencv-137` + `liquiddsp-035` + `dolphin-099`). Gain over A 15-79x, B 20-67x, C 1.36-2.8x, D 1.72-2.7x, E 1.99-3.2x.
  - Compiled with AVX-512 allowed: **E** (`opencv-137` + `liquiddsp-035`). Gain over A 30-104x, B 41-117x, C 1.85-2.9x, D 1.19-1.69x, F 1.19-1.70x.

## Notes

- See the path `nearest-pattern-of-a-grouping` if the cells hold group numbers, and groups may be exchanged.
- The list holds one word for each entry in D to F, and the pattern is turned into its two words once for each search.
- Keep the order of the bits the same in the pattern and in the list, also for a turned pattern. More than 64 cells need several words.
- Without the instruction that counts bits D is the best of the word versions, and C is as good or better.
- E looks for the place of the smallest count without a test: leave an empty list out before.
