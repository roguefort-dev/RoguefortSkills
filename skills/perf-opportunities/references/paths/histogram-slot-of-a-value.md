# Histogram slot of a value

Problem: Find the slot of a histogram for a value; the slots divide each doubling into four equal parts.

Search words: log2, bucket, bit scan, hdr histogram, percentile

## Versions

- **A**: a search by halves in the list of limits
- **B**: the same search with conditional moves in place of branches
- **C**: the value is compared as a signed number with every limit, and the answers are added up. Not if a value can be 2^63 or more.
- **D** `mimalloc-031`: place of the highest bit and the two bits after it; branches for values outside. Not if the limits of the slots are given and follow no such rule.
- **E** `mimalloc-031`: the same, but the value is first cut to the range, without branches. Not if the limits of the slots are given and follow no such rule.
- **F**: the value is cut to the range and converted to a 64-bit float; its exponent and first digits are the slot. Not if the limits of the slots are given and follow no such rule.
- **G** `aeron-070`: a table by the place of the highest bit gives the first slot, and the next three limits are compared
- **H**: the logarithm of the library. Not if the limits of the slots are given and follow no such rule.

## Go straight to

- hits: all values inside the slots:
  - Compiled for plain x86-64: **F**. Gain over A 4.5-26x, B 2.5-4.8x, C 26-46x, D 1.05-1.40x, E 1.32-1.94x, G 1.61-2.8x, H 18-29x.
    - If the limits of the slots are given and follow no such rule: **G** (`aeron-070`). Gain over A 2.4-9.5x, B 1.07-2.1x, C 12-21x.
  - Compiled with AVX-512 allowed: **D** (`mimalloc-031`). Gain over A 5.2-29x, B 3.2-4.0x, C 7.5-8.5x, E 1.17-1.49x, F 1.04-1.36x, G 1.66-2.3x, H 28-30x.
    - If the limits of the slots are given and follow no such rule: **G** (`aeron-070`). Gain over A 3.1-17x, B 1.79-2.4x, C 3.8-4.9x.
- hits: one in ten values outside the slots: **F**. Gain over A 22-27x, B 3.0-3.7x, C 6.9-33x, D 1.51-1.75x, E 1.13-1.59x, G 1.53-1.88x, H 19-24x.
  - If the limits of the slots are given and follow no such rule: **G** (`aeron-070`). Gain over A 12-16x, B 1.69-2.0x, C 4.2-18x.
- Anything else: **G** (`aeron-070`), the best over all measured cases without special needs. Gain over A 2.4-17x.

## Notes

- See the path `take-one-of-the-largest` if the slots are lists from which a large block is taken.
- See the path `counts-by-size-class` if there are only a few classes with fixed limits.
- G works for any limits, as long as no more than three limits lie strictly between two neighbouring powers of two. For more, compare more limits or take B.
- A 32-bit float is not enough for F: it rounds a value just below a limit up. A 64-bit float does the same for limits above 2^53, and the logarithm in H fails even a little earlier.
- If slots of equal width are good enough, `tigerbeetle-164`, a single shift finds the slot, but small and large values are not told apart equally well.
