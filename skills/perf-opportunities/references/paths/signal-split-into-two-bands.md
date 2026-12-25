# Signal split into two bands

Problem: Split a signal into a low and a high band, each at half the rate.

Search words: filter bank, wavelet, qmf, polyphase, half-band

## Versions

- **A**: both filters run over all samples, and every second result is thrown away
- **B**: both filters run at every second sample only
- **C** `speexdsp-056`: at every second sample one sum over the even and one over the odd weights; the bands are their sum and their difference; a plain loop. Not if the weights of the high filter are not those of the low one with every second sign changed.
- **D** `speexdsp-056`: the same with eight partial sums, so that the compiler can use lanes. Not if the weights of the high filter are not those of the low one with every second sign changed.
- **E** `speexdsp-056`: the two samples that share a weight, one from each end, are joined before the multiplication. Not if the weights of the high filter are not those of the low one with every second sign changed.
- **F** `speexdsp-056` + `cmsisdsp-007`: the samples are split into even and odd ones first; then 32 results side by side, one weight after the other. Not if the weights of the high filter are not those of the low one with every second sign changed.

## Go straight to

- size: any: **F** (`speexdsp-056` + `cmsisdsp-007`). Gain over A 4.9-7.2x, B 2.5-3.5x, C 1.46-4.8x, D 1.17-1.92x, E 1.75-3.8x.
  - If the weights of the high filter are not those of the low one with every second sign changed: **B**. Gain over A 1.95-2.1x.

## Notes

- See the path `correlation-at-many-lags` if every result is wanted, not each second one.
- See the path `rate-lowered-by-a-large-factor` if only the low band is wanted, at a quarter of the rate or less.
- E also needs weights that are the same from both ends.
- Blocks need an even number of samples, and as many samples behind the block as there are weights.
- Not exactly the same result: within rounding.
