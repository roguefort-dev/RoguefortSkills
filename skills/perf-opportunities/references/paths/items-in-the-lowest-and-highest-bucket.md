# Items in the lowest and highest bucket

Problem: For each of many scales, round the scaled values and add up the squared rounding error of all, of those in the lowest and of those in the highest bucket.

Search words: quantization

## Versions

- **A**: lowest and highest are followed while reading; a branch restarts the sum at each new extreme
- **B** `libdeflate-032`: the same, but the sums are restarted by selects
- **C** `astcenc-043`: smallest and largest value are found once, then mapped for each scale; the loop only compares buckets. Not if the mapping can turn a larger value into a smaller bucket.
- **D** `kfr-026` + `astcenc-043`: the same, and the end of each bucket is turned back into a limit for the raw values. Not if the mapping can turn a larger value into a smaller bucket.
- **E** `libdeflate-032`: 8 values in a vector; each lane restarts its own sums, and lanes without the final extreme are dropped at the end. Needs AVX2.
- **F** `astcenc-043`: the extremes are found once, then 8 values in a vector for each scale. Needs AVX2. Not if the mapping can turn a larger value into a smaller bucket.
- **G** `astcenc-043`: the extremes are found once, then each value goes through 8 scales in a vector. Needs AVX2. Not if the mapping can turn a larger value into a smaller bucket.

## Go straight to

- size: any: **G** (`astcenc-043`). Gain over A 9.6-21x, B 9.5-15x, C 7.4-11x, D 8.4-10x, E 1.66-3.2x, F 1.12-2.6x.
  - On a processor without AVX2: **C** (`astcenc-043`). Gain over A 1.84-1.94x, B 1.34-1.44x, D 0.96-1.22x.
    - If the mapping can turn a larger value into a smaller bucket: **B** (`libdeflate-032`). Gain over A 1.35-1.37x.

## Notes

- E and F add the values in another order, the others in the original order.
- E and F as measured need a number of values that divides by 8, and G such a number of scales. Handle the rest apart.
- All forms need at least one value, no NaN, and scaled values from zero to below the largest 32-bit integer. The rounding cuts towards zero after adding a half, and the conversions treat other values in different ways.
- In D a value that lies right on the limit of a bucket can be counted in the other bucket, because the limit is not rounded as in the loop. Values and scales were chosen so that this could not happen; with other ones test the limit with the rounding of the loop.
- Not exactly the same result: within the rounding of the sums.
