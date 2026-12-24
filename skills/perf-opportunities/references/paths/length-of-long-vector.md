# Length of long vector

Problem: The length (2-norm) of a vector without squares that leave the number range.

## Versions

- **A**: hypot after hypot
- **B**: a scale checked for each item
- **C**: the largest entry first, all divided by it
- **D** `eigen-063`: the largest entry first, all multiplied with a power of two
- **E** `eigen-062`: block by block, dividing by the largest of the block
- **F** `eigen-062` + `eigen-063`: block by block, power of two
- **G** `eigen-062` + `eigen-063`: the same in blocks of 256
- **H** `opus-030`: a plain sum of squares, checked at the end; the safe way only if the check fails
- **I**: a plain sum of squares, not safe
- **J**: (many complex sizes) hypot for each number
- **K**: (many complex sizes) scaled by the larger part
- **L** `opus-030`: (many complex sizes) plain square roots, the peak checked at the end

## Go straight to

- ordinary values, any length: **H** (`opus-030`). Faster than A 3.3-142x, B 1.37-18x, C 1.99-10x, D 1.88-3.9x, E 2.3-9.6x, F 1.47-4.0x, G 1.1-4.5x.
- very large or very small values are common: **F** (`eigen-062` + `eigen-063`). Faster than A 1.24-65x, B 0.94-25x, C 1.07-4.6x, D 0.9-1.37x, E 1.11-4.2x, G 0.75-1.33x, H 1.07-2.3x. Slower in some cases than G (most in "20000000 floats, near 1e-200", all instructions).
- complex sizes, ordinary values: **L** (`opus-030`). Faster than J 2.7-8.8x, K 1.83-6.0x.
- complex sizes, very large values are common: **K** (as described above). Faster than J 1.45-1.47x, L 1.61-1.79x.
