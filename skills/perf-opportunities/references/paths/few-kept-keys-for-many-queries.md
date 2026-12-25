# Few kept keys for many queries

Problem: A mask keeps part of a list, and each of many queries on the device adds something up over the kept items.

Search words: sparse mask, bitmap, compaction, attention mask

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: every query goes over all items and tests each one
- **B** `polars-116`: the mask becomes one bit for each item, and every query walks over the set bits word by word
- **C** `ggmlvk-003`: count, running sum and write give a list of the kept items in order, and every query goes over the list
- **D** `ggmlvk-003` + `ffx-045`: the same list, but each subgroup takes its places with one atomic addition
- **E** `ggmlvk-003`: the same list, but each item takes its place with an atomic addition of its own

## Go straight to

- hits: about 1% kept: **E** (`ggmlvk-003`). Gain over A 22x, B 1.63x, C 1.00x, D 0.99x.
- hits: 10% kept or more: **B** (`polars-116`). Gain over A 1.68-3.4x, C 1.02-2.3x, D 1.02-2.3x, E 1.08-4.3x.
- Anything else: **B** (`polars-116`), the best over all measured cases without special needs. Gain over A 1.68-13x.

## Notes

- See the path `dear-work-for-a-few-items` if each kept item is worked on once.
- The order of the list in D and E changes from run to run, and so do the last bits of a sum of floats. C keeps the order.
- Not exactly the same result: within the order of adding: with floats the last bits can differ.
