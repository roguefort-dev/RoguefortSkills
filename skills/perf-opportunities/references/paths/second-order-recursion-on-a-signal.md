# Second order recursion on a signal

Problem: Run a second-order recursive filter (biquad) over one signal.

Search words: iir, direct form, look-ahead, state space

## Versions

- **A**: the last inputs and outputs are written to an object in memory at each sample
- **B** `kfr-022`: the last inputs and outputs are kept in local variables, and the term with the newest output comes in early
- **C** `kfr-022` + `ppsspp-247`: the same, but four inputs are read before the four steps are written out
- **D** `kfr-022` + `opus-058`: the term with the newest output is added last
- **E** `kfr-022` + `opus-064`: two outputs for each pass; the second one is written in terms of the outputs before the first
- **F** `kfr-022` + `cmsisdsp-034`: four outputs for each pass, as a sum of columns of a table made from the coefficients
- **G** `kfr-022` + `speexdsp-055`: the transposed form: two sums are carried on instead of old inputs and outputs
- **H** `kfr-022` + `speexdsp-055` + `cmsisdsp-035`: the transposed form with the state in one vector

## Go straight to

- size: any: **E** (`kfr-022` + `opus-064`). Gain over A 4.8-5.0x, B 2.9-3.0x, C 2.9-3.0x, D 1.20-1.21x, F 1.09-1.17x, G 2.4x, H 2.4x.

## Notes

- See the path `one-recursive-filter-on-several-channels` if several channels go through the same filter.
- See the path `cascade-of-second-order-stages` if the signal goes through several such filters.
- See the path `last-value-of-a-smoothing-filter` if only the last output of a first-order filter is needed.
- The rounding errors matter for low frequencies with a narrow peak. At 40 Hz E had the smallest error, and the others about three times as much; at 2,000 Hz all were alike. Compare with a filter in 64 bits.
- The state of the transposed form is another one than that of the others. Do not carry it over when the form is changed.
- C gave no gain over B. C, E and F need a loop for the samples that are left over.
- Not exactly the same result: within rounding of 32-bit floats: about 1 part in a million of full scale for a filter in the middle of the range, up to 5 parts in 100 for a narrow peak at 40 Hz.
