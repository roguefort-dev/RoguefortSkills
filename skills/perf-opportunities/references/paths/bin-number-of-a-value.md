# Bin number of a value

Problem: Scale values between a smallest and a largest one to the number of a bin; the largest value may not land one bin too high.

Search words: bucket, clamp, rounding

## Versions

- **A**: scaled, turned into a whole number, then the smaller of it and the last bin
- **B**: the smaller of the scaled value and the number of bins minus a half is taken as a float, then turned into a whole number
- **C** `embree-042`: the scale is made 1% smaller once; no limit for each value

## Go straight to

- size: up to a few 100,000 values; use: only the numbers of the bins: **C** (`embree-042`). Gain over A 1.00-2.0x, B 1.04-1.45x.
- size: millions of values, more than the caches hold; use: only the numbers of the bins: **A**. Gain over B 0.99-1.03x, C 1.00-1.07x.
- size: any; use: counts and bounds of each bin are updated at once, as in a tree build: **C** (`embree-042`). Gain over A 1.01-1.89x.
- Anything else: **C** (`embree-042`), the best over all measured cases without special needs. Gain over A 0.93-2.0x.

## Notes

- The scale must shrink by less than one bin in all: 1% is right for about 32 bins; with some hundred bins it leaves the last ones empty, so take a smaller share.
- In every version: leave out NaN, and test for a largest value equal to the smallest one before the scale is worked out.
- Not exactly the same result: within the borders of the bins: C makes each bin about 1% wider, so a value in the lower part of a bin may land one bin lower; A and B are equal.
