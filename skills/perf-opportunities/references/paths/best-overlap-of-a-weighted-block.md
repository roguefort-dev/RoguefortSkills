# Best overlap of a weighted block

Problem: Compare a weighted block of sound with a longer signal at many places and find the place where it fits best.

Search words: cross-correlation, lag, pitch, decimation

## Versions

- **A**: for each place the sum of weight times block times signal
- **B** `cmsisdsp-007`: the same sum for 4 places in one pass
- **C** `soundtouch-021`: the block is multiplied with the weights once; then a sum of two factors for each place
- **D** `soundtouch-021` + `cmsisdsp-007`: the block weighted once, and 4 places in one pass

## Go straight to

- size: a single place: **A**. Gain over B 1.01-1.19x, C 1.04-1.56x, D 1.26-1.57x.
- size: 3 places or more, blocks of 64 or 512 samples: **C** (`soundtouch-021`). Gain over A 1.03-1.29x, B 1.01-1.45x, D 1.04-1.46x.
- size: 16 places or more, blocks of 2,048 samples: **B** (`cmsisdsp-007`). Gain over A 1.10-1.32x, C 0.98-1.29x, D 0.99-1.06x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `correlation-at-many-lags` if there are no weights.
- The results are equal to the last bit only if weight times block is multiplied first in every version.
- The blocks were multiples of 8 samples. Add a rest by hand.
- The weighted block has to be made again when the block changes. In fixed point it loses digits.
