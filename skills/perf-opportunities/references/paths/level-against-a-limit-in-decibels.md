# Level against a limit in decibels

Problem: Decide for samples or blocks of samples whether their level is above a limit given in decibels.

Search words: log, envelope, compressor

## Versions

- **A**: magnitude and 20 * log10 for each sample, then the comparison
- **B**: power and 10 * log10 for each sample
- **C** `h2o-080`: a rough logarithm from the exponent bits and a polynomial for each sample. Not exact.
- **D**: 10 * log10 of the mean power of each block
- **E** `h2o-080`: the same rough logarithm for each block. Not exact.
- **F**: 10 * log10 of a smoothed power, compared with two limits of a gate
- **G** `liquiddsp-041`: the limit is turned into a power once, when it is set; powers are compared
- **H** `liquiddsp-041`: both limits of the gate are turned into powers once

## Go straight to

- shape: each sample alone: **G** (`liquiddsp-041`). Gain over A 14-40x, B 11-38x, C 2.3-5.3x.
- shape: the mean of each block: **G** (`liquiddsp-041`). Gain over D 1.23-2.2x, E 1.20-2.1x.
- shape: a smoothed level that opens and closes a gate: **H** (`liquiddsp-041`). Gain over F 1.58-1.98x.

## Notes

- See the path `logarithm-of-array` if the decibels themselves are needed.
- Keep the decibels where people read them, and convert there. A level of zero is below every limit in all versions.
- The rough logarithm may decide otherwise within 0.02 decibels of the limit.
- Not exactly the same result: within the rounding of the limit.
