# Weights for every phase of a filter

Problem: Fill the table of weights of a windowed-sine filter for every phase.

Search words: sinc, kaiser, bessel, symmetry, filter bank

## Versions

- **A**: sine and two cosines of the library for each weight
- **B** `ffmpeg-279`: half of the phases; the other half is the same in reversed order
- **C** `ffmpeg-279`: half of the phases, and the second cosine of the window follows from the first
- **D** `ffmpeg-279`: that, and the sine goes from weight to weight by a product and a subtraction, starting from library values in each phase
- **E** `ffmpeg-279` + `kfr-027`: that, and the cosine of the window goes on in the same way; no library call is left inside a phase

## Go straight to

- size: any: **E** (`ffmpeg-279` + `kfr-027`). Gain over A 7.6-13x, B 4.0-6.7x, C 3.1-5.2x, D 2.3-4.7x.

## Notes

- Work in 64 bits and start each phase from library values: the errors of the recurrence grow with the number of weights. Up to 256 weights in a phase were tested.
- The mirror needs a symmetric window and an even number of weights.
- Not exactly the same result: within rounding: at most 0.000001, the largest weight being about 1.
