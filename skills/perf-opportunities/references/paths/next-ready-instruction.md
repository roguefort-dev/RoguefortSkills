# Next ready instruction

Problem: Put the instructions of a block into an order in which each one comes after its inputs, and the most expensive one that is ready comes next.

Search words: instruction scheduling, topological sort, list scheduling

## Versions

- **A**: at each step all instructions that are left are sorted by cost, and the first ready one is taken
- **B**: the instructions are sorted by cost once; each step reads the list until one is ready
- **C** `h2o-107`: the ready instructions lie in a list of their own; each step looks for the most expensive one there
- **D** `h2o-107` + `sqlite-009`: the ready instructions lie in a heap
- **E** `h2o-107` + `h2o-106`: the ready instructions lie in one list for each cost, with a bit for each list that is not empty. Not if the costs are not small whole numbers.

## Go straight to

- size: about 12 instructions: **D** (`h2o-107` + `sqlite-009`). Gain over A 2.8-2.9x, B 1.13-1.25x, C 1.44-1.46x, E 1.43-1.68x.
- size: 150 instructions or more: **E** (`h2o-107` + `h2o-106`). Gain over A 7.7-14x, B 1.79-6.7x, C 1.27-64x, D 0.96-2.5x.
  - If the costs are not small whole numbers: **D** (`h2o-107` + `sqlite-009`). Gain over A 5.5-9.1x, B 1.08-3.0x, C 0.96-26x.
- Anything else: **D** (`h2o-107` + `sqlite-009`), the best over all measured cases without special needs. Gain over A 2.8-9.1x.

## Notes

- If other people compare the output, give ready instructions of equal cost a fixed order. In E this takes extra care.
- The costs must be known before and stay the same: B, D and E do not see a later change. The graph must have no cycle.
- Not exactly the same result: within the order of ready instructions of equal cost.
