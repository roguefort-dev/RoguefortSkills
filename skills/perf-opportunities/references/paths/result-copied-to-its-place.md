# Result copied to its place

Problem: A kernel computes rows of numbers, and each row has to go to a place that a table gives.

Search words: permutation, scatter, intermediate buffer, reorder

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the result goes to a temporary buffer, and a second dispatch copies each row to its place
- **B**: the same, but a copy command of the device replaces the second dispatch; only for rows that stay in order
- **C** `haproxy-070` + `kfr-040`: the kernel looks up the place of the row and writes there at once

## Go straight to

- size: any: **C** (`haproxy-070` + `kfr-040`). Gain over A 1.96-2.0x, B 1.67x.

## Notes

- See the path `result-needed-in-two-places` if somebody else reads the temporary buffer.
- See the path `format-changed-in-several-passes` if the passes also change the type of the numbers.
- The output must be another buffer than the input, because its places can still hold numbers that were not read yet.
