# Two small results of one loop

Problem: Count the numbers of a list that lie below a limit, and add them up.

Search words: filter, branchless, mask, predicate

## Versions

- **A**: a comparison and a branch for each number
- **B**: two variables; the comparison becomes a mask that is applied to the 1 and to the number
- **C** `mimalloc-066`: one 64-bit variable: the sum in its upper half, the count in its lower half, both raised by one addition. Not if there can be more than 65,536 numbers between two unpackings, or one of them can be 65,536 or more.
- **D** `seastar-085`: the count in lanes of 16 bits, the sum in lanes of 32 bits, 8 numbers at a time; the lanes are emptied into wide variables before they can run over

## Go straight to

- size: 16 numbers:
  - Compiled for plain x86-64: **D** (`seastar-085`). Gain over A 8.5x, B 1.46x, C 1.37x.
  - Compiled with AVX-512 allowed: **C** (`mimalloc-066`). Gain over A 14x, B 1.20x, D 1.33x.
    - If there can be more than 65,536 numbers between two unpackings, or one of them can be 65,536 or more: **B**. Gain over A 11x, D 1.10x.
- size: 1,000 numbers or more: **D** (`seastar-085`). Gain over A 9.8-37x, B 1.16-4.0x, C 1.02-3.7x.
- Anything else: **D** (`seastar-085`), the best over all measured cases without special needs. Gain over A 8.5-37x.

## Notes

- See the path `four-small-numbers-through-the-same-steps` if the results are doubled and added to each other from step to step.
- The numbers have 16 bits. D empties its lanes after 30,000 steps of 8 numbers; it uses only instructions that every 64-bit x86 processor has.
- Between 10 and 90 of 100 numbers passed. The time of A depends on it, that of the others does not.
