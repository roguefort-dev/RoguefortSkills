# Largest value of all threads

Problem: Find the largest value of all selected items, in groups of eight, in one place that all threads share.

Search words: reduction, contention, compute shader

## Versions

- **A**: a lock around the value for each item
- **B**: an atomic maximum for each item
- **C** `ffx-045`: the largest value of the group is found first, then one atomic maximum

## Go straight to

- hits: 1 item of 8 is selected: **B**. Gain over A 1.17-7.6x, C 0.97-1.10x.
- hits: half of the items or more are selected: **C** (`ffx-045`). Gain over A 1.36-56x, B 1.11-8.1x.
- Anything else: **C** (`ffx-045`), the best over all measured cases without special needs. Gain over A 1.09-56x.

## Notes

- See the path `numbers-handed-out-to-groups` if each item needs a number of its own.
- C also reports a group without a selected item: begin the search in the group with the smallest possible value.
