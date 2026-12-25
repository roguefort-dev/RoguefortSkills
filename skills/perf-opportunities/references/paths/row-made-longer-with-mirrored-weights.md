# Row made longer with mirrored weights

Problem: Make a row 2, 4 or 8 times longer; each output is a sum over 5 inputs, and the weights of the phases are mirrored.

Search words: upsample, polyphase, interpolation, symmetric, fir

## Versions

- **A**: the table holds half of the phases; every product computes a mirrored index
- **B** `ffmpeg-071`: all phases are written out; the weights of one tap for all phases lie side by side, so that one input is multiplied by a whole vector
- **C** `ffmpeg-071`: the same loop, compiled for AVX2. Needs AVX2.
- **D** `ffmpeg-071`: all phases are written out, the five weights of one phase side by side. Needs AVX2.
- **E** `ffmpeg-071`: the weights as in D; eight inputs are computed at once for each phase. Needs AVX2.
- **F** `opus-023`: the table stays halved; two mirrored phases are computed at once, one of them with the inputs read backwards. Needs AVX2.

## Go straight to

- size: any: **C** (`ffmpeg-071`). Gain over A 3.9-18x, B 0.85-2.8x, D 0.83-1.36x, E 0.90-3.5x, F 0.80-2.5x. Slower than B in "8 times longer, rows of 256: ns per output" (compiled with AVX-512), D in "8 times longer, rows of 2048: ns per output" (compiled with AVX-512), F in "8 times longer, rows of 256: ns per output" (compiled with AVX-512).
  - On a processor without AVX2: **B** (`ffmpeg-071`). Gain over A 3.4-9.0x.

## Notes

- See the path `rate-raised-by-a-broken-factor` if the factor is not a whole number.
- See the path `rate-raised-by-a-power-of-two` if the filter must be long and steep, as for sound.
- See the path `weights-for-any-fraction` if the places between the inputs can be any fraction.
- Compiled with AVX-512 allowed, B and C should be the same code, and still one of them was up to a quarter slower. Smaller differences than that between B, C, D and F say nothing.
- If the weights change for each row, writing them out costs little from about 256 inputs on, but it can cost much for a row of a dozen.
- Not exactly the same result: within rounding: only F adds the products of half of the outputs in the opposite order; B to E give the same bits as A.
