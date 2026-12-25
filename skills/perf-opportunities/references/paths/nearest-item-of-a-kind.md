# Nearest item of a kind

Problem: For items of a row, find the last one before them that is of a certain kind.

Search words: bit scan, leading zeros, predecessor

## Versions

- **A**: a walk back from each item that asks
- **B** `esbuild-004`: only the items since the last search are looked at; else the old answer holds
- **C** `esbuild-004`: a cursor walks over all items up to the place that asks, and keeps the last one of that kind
- **D** `croaring-030`: the answer is carried along in the loop over all items
- **E** `dolphin-173`: a bit for each item; the highest set bit before the place is the answer

## Go straight to

- size: any: **D** (`croaring-030`). Gain over A 1.75-422x, B 1.14-5.5x, C 1.33-2.7x, E 1.75-10x.

## Notes

- See the path `next-item-that-counts` if the search goes forward.
- The walk back and the bits answer questions in any order; the three others need them in rising order.
