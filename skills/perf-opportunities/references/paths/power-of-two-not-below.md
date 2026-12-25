# Power of two not below

Problem: Find the smallest power of two that is not below a size, between a least and a largest value.

Search words: round up, leading zeros, clz, clamp, capacity

## Versions

- **A**: the least value is doubled in a loop until it is large enough
- **B** `netty-095`: two branches for sizes beyond the limits, then the highest set bit of size - 1 is counted
- **C** `netty-095`: the size is brought between the limits by selection, then the highest set bit is counted
- **D**: the size is brought between the limits by selection, then the library function for the next power of two
- **E** `jpegturbo-033`: the limits by selection, then the number of bits is read from a table of 257 bytes
- **F** `netty-095`: the limits by selection, then the highest bit is spread downwards with shifts

## Go straight to

- use: each result alone; hits: sizes on both sides of the limits in no order: **C** (`netty-095`). Gain over A 7.2-7.6x, B 2.9-3.0x, D 1.05-1.26x, E 1.69-1.74x, F 1.51-1.75x.
- use: each result alone; hits: nearly all sizes between the limits, or nearly all above: **B** (`netty-095`). Gain over A 1.12-7.0x, C 0.94-1.22x, D 1.02-1.43x, E 1.13-1.40x, F 1.51-1.97x.
- use: the next size depends on the last result; hits: sizes that vary: **B** (`netty-095`). Gain over A 2.1-3.2x, C 0.92-1.62x, D 1.00-1.59x, E 1.37-3.7x, F 1.60-2.4x.
- use: the next size depends on the last result; hits: the result is nearly always the same: **A**. Gain over B 1.65-1.72x, C 1.52-1.71x, D 1.71-2.0x, E 3.3-3.9x, F 3.4x.
- Anything else: **C** (`netty-095`), the best over all measured cases without special needs. Gain over A 0.59-7.6x. Slower than A in "near 1,000, chained, ns per size" (compiled with AVX-512).

## Notes

- See the path `largest-size-against-a-limit` if only a limit from above is wanted.
- The limits were 256 and 16,384, both powers of two. Without a limit from above the shift can overflow for the largest sizes.
- The processor guesses the branches of the loop, so a result that is always the same is known before the size is. That is why the loop wins the last case.
