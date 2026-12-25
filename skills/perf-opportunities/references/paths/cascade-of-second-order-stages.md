# Cascade of second order stages

Problem: Send a signal through a cascade of second-order filters (biquads).

Search words: iir, recursive filter, transposed

## Versions

- **A**: b0 v + b1 x1 + b2 x2 - a1 y1 - a2 y2 as written, so that the value from the stage before goes through all additions
- **B** `ffmpeg-095`: the terms with old values are added first, in pairs; the value from the stage before comes in the last addition
- **C** `opus-058`: the newest result of the same stage (y1) comes in the last addition
- **D** `ffmpeg-095` + `opus-058`: y1 in the last addition but one, the value from the stage before in the last
- **E** `speexdsp-055`: transposed form: two partial sums for each stage instead of four old values
- **F** `speexdsp-055` + `cmsisdsp-035`: transposed form with both partial sums in one vector, which is shifted by a lane after each sample
- **G** `speexdsp-055`: transposed form; each stage runs over the whole block before the next one starts
- **H** `speexdsp-055` + `ffmpeg-174`: transposed form; four neighbouring stages in the lanes of one vector, each lane one sample behind the one before

## Go straight to

- size: 1 stage: **G** (`speexdsp-055`). Gain over A 2.6-2.7x, B 2.7x, C 1.22-1.24x, D 1.98-2.0x, E 1.67-1.70x, F 1.67-1.70x, H 0.96-0.98x.
- size: 2 stages: **C** (`opus-058`). Gain over A 2.1x, B 2.2x, D 1.73x, E 1.34x, F 1.36x, G 1.45-1.46x, H 1.38-1.39x.
- size: 4 stages or more: **H** (`speexdsp-055` + `ffmpeg-174`). Gain over A 2.6-3.6x, B 1.23-2.8x, C 1.63-2.8x, D 1.34-2.5x, E 1.23-2.1x, F 1.36-2.5x, G 3.1-3.3x.
- Anything else: **H** (`speexdsp-055` + `ffmpeg-174`), the best over all measured cases without special needs. Gain over A 1.51-3.6x.

## Notes

- See the path `many-resonators-on-one-input` if all filters read the same input and their outputs are added.
- See the path `second-order-recursion-on-a-signal` if the signal goes through one filter.
- G and H need a block of samples; if single samples must come out at once, take D or E.
- The transposed forms (E to H) keep other numbers as their state. If the factors change while the signal runs, they give another transition than A to D.
- H works on groups of four stages; those left over run one after the other as in G.
- Not exactly the same result: within rounding, because the sums are taken in another order.
