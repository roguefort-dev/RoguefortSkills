# Dear work for a few items

Problem: A compute kernel does long work for the items of a list that a mask keeps, and nothing for the others.

Search words: sparse mask, indirect dispatch, compaction, culling

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: one lane for each item, which tests the mask and stops if the item is ruled out
- **B** `ggmlvk-003` + `ffx-046`: count, running sum and write give a list of the kept items in order; an indirect dispatch starts one lane for each
- **C** `ffx-045` + `ffx-046`: the same, but each subgroup takes places in the list with one atomic addition
- **D** `ffx-046`: the same, but each kept item takes its place with an atomic addition of its own

## Go straight to

- use: long work for each item (hundreds of steps); order: kept items scattered: **C** (`ffx-045` + `ffx-046`). Gain over A 1.88-7.6x, B 1.08-2.1x, D 1.07-1.62x.
- use: long work for each item (hundreds of steps); order: kept items in runs longer than a subgroup: **A**. Gain over B 1.40x, C 1.06x, D 1.19x.
- use: short work for each item (a few steps): **A**. Gain over B 1.71-1.98x, C 0.91-1.22x, D 1.32-2.6x.
- Anything else: **C** (`ffx-045` + `ffx-046`), the best over all measured cases without special needs. Gain over A 0.82-7.6x. Slower than A in "4194304 items, 50% kept, 8 steps".

## Notes

- See the path `few-kept-keys-for-many-queries` if many queries go over the same kept items.
- The lists of C and D have another order in each run. That is no fault if every item writes to its own place.
