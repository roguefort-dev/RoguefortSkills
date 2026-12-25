# Lanes inside the row

Problem: Make a mask for a block of lanes that is set only for the lanes between two limits of the row.

Search words: maskload, sliding window

## Versions

- **A**: an array is written lane by lane and then loaded as a vector
- **B** `svtav1-094`: the numbers of the lanes are compared with both limits, spread to all lanes
- **C** `pcsx2-262`: two loads from a table of ones and zeros, each at an offset that depends on a limit
- **D**: a table with a finished mask for each pair of limits
- **E**: blocks at an edge are told by a branch; only they use the array
- **F** `svtav1-094`: the comparison only for blocks at an edge
- **G** `pcsx2-262`: the two loads only for blocks at an edge

## Go straight to

- rate: every second block lies at an edge: **B** (`svtav1-094`). Gain over A 3.2-3.9x, C 1.38-2.0x, D 2.1-2.4x, E 3.8-4.7x, F 3.0-3.6x, G 2.9-4.1x.
- rate: hardly any block lies at an edge: **E**. Gain over A 1.01-1.29x, B 1.01-1.95x, C 2.0-2.7x, D 2.1-2.7x, F 0.99-1.20x, G 1.00-1.09x.
- Anything else: **B** (`svtav1-094`), the best over all measured cases without special needs. Gain over A 0.66-3.9x. Slower than A in "an edge at one block in 32: ns per block" (compiled for plain x86-64).

## Notes

- See the path `one-bit-of-a-wide-register` if only a single bit must be set.
- C, D and G must first hold both limits between zero and the number of lanes, or they read outside their table. Compute the two places in whole registers and without a branch.
