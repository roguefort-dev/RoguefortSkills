# Middle and side back to two channels

Problem: Make left and right again from their mean (rounded down) and their difference.

Search words: flac, mid/side, stereo

## Versions

- **A**: the lost lowest bit is added back with a branch, then half of sum and difference
- **B** `duckstation-301`: the same formula without a branch, in a loop that the compiler vectorizes
- **C** `sqlite-110`: twice the middle OR the lowest bit of the difference
- **D**: right = middle - (side >> 1), left = right + side

## Go straight to

- size: any: **D**. Gain over A 6.3-25x, B 1.01-1.26x, C 1.01-1.27x.

## Notes

- See the path `sign-in-the-lowest-bit` if signs that were folded into the lowest bit must be unfolded.
- See the path `two-channels-or-their-sum-and-difference` if the block is coded and the form is still to be chosen.
- The first three double the middle: for samples that use all bits of the number type this overflows; the last one does not double it.
