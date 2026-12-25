# Length of transform blocks

Problem: Run a long symmetric filter over two channels of sound.

Search words: fir, fft, convolution, overlap-save

## Versions

- **A**: every weight for every output
- **B** `liquiddsp-007` + `pffft-029` + `pffft-003`: blocks through a transform of twice the filter length; the bins stay unsorted and take a real factor
- **C** `r8brain-032` + `liquiddsp-007` + `pffft-029` + `pffft-003`: the same with a transform twice as long as in B. Not if a result may not come several filter lengths late.
- **D** `r8brain-032` + `liquiddsp-007` + `pffft-029` + `pffft-003`: 4 times as long as in B. Not if a result may not come several filter lengths late.
- **E** `r8brain-032` + `liquiddsp-007` + `pffft-029` + `pffft-003`: 8 times as long. Not if a result may not come several filter lengths late.
- **F** `r8brain-032` + `liquiddsp-007` + `pffft-029` + `pffft-003`: 16 times as long. Not if a result may not come several filter lengths late.
- **G** `r8brain-032` + `liquiddsp-007` + `pffft-029` + `pffft-003`: 32 times as long. Not if a result may not come several filter lengths late.
- **H** `speexdsp-060` + `liquiddsp-007` + `pffft-003`: the filter cut into 4 pieces, each with a transform of its own; the transforms of the last blocks are kept

## Go straight to

- size: a filter of about 60 weights: **E** (`r8brain-032` + `liquiddsp-007` + `pffft-029` + `pffft-003`). Gain over A 1.13-1.36x, B 1.48-1.65x, C 1.08-1.15x, D 1.00-1.10x, F 1.07-1.10x, G 1.11-1.12x, H 1.69-1.80x.
  - If a result may not come several filter lengths late: **A**. Gain over B 1.09-1.46x, H 1.24-1.60x.
- size: a filter of about 250 weights or more: **D** (`r8brain-032` + `liquiddsp-007` + `pffft-029` + `pffft-003`). Gain over A 4.6-77x, B 1.39-1.57x, C 1.00-1.13x, E 0.94-1.09x, F 0.97-1.53x, G 0.99-1.99x, H 1.56-1.66x.
  - If a result may not come several filter lengths late: **B** (`liquiddsp-007` + `pffft-029` + `pffft-003`). Gain over A 3.2-52x, H 1.05-1.19x.
- use: the first result must come soon (fewest new samples): **A**. Gain over B 66-4098x, C 194-12290x, D 450-28670x, E 962-61440x, F 1986-127000x, G 4034-258100x, H 32-1024x.
- Anything else: **B** (`liquiddsp-007` + `pffft-029` + `pffft-003`), the best over all measured cases without special needs. Gain over A 0.69-52x. Slower than A in "63 weights, ns for each output" (compiled with AVX-512).

## Notes

- The real factor in B to G is only correct for a symmetric filter that is centred at zero; H takes any filter.
- An infinite value or one that is not a number spoils its whole block and both channels in all versions but A.
- Not exactly the same result: within rounding errors of the largest input in either channel.
