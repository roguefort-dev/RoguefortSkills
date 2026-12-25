# Position of each output between inputs

Problem: Work out, for each output of a change of sampling rate, the input in front of it and the fraction behind it.

Search words: resampler, phase, fixed point, polyphase, remainder

## Versions

- **A**: count * input rate / output rate, with a division for each output
- **B**: count * step, one output at a time, with a conversion that tests the range
- **C**: count * step for 8 outputs at a time, with a conversion that does not test the range
- **D**: the step is added to the position each time
- **E** `speexdsp-027`: the step is kept as a whole part, a rest and a denominator; the rest is added, and at the denominator one input more is taken
- **F** `liquiddsp-040`: the fraction is a whole number of 64 bits, and its carry is added to the input number
- **G** `liquiddsp-040`: one number of 64 bits holds the input in its upper 16 bits and the fraction in the lower 48; the step is added to it. Not if a block moves on by more than 65,535 inputs.

## Go straight to

- use: only the positions are worked out: **G** (`liquiddsp-040`). Gain over A 5.6-12x, B 4.0-7.1x, C 1.15-1.64x, D 4.1-9.7x, E 3.2-5.1x, F 1.88-4.3x.
  - If a block moves on by more than 65,535 inputs: **C**. Gain over A 4.8-7.4x, B 3.5-4.3x, D 3.5-5.9x, E 2.8-3.1x, F 1.62-2.6x.
- use: a weighted sum over about 16 inputs follows for each output: **C**. Gain over A 1.14-1.24x, B 1.09-1.13x, D 1.09-1.19x, E 1.06-1.09x, F 1.02-1.06x, G 0.98-0.99x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 1.14-7.4x.

## Notes

- See the path `positions-by-a-broken-step` if only the whole position is needed.
- Errors after 10 million outputs: the whole part with a rest is exact for ever; the added float step drifts most, up to the tolerance above; the others stay far below it.
- Before each block the exact position is brought back to a small number, so that the 16 bits last. The version with the rest needs rates that are whole numbers after scaling, with a denominator below 2^31.
- With a sum behind it the work for the positions is only a small part of the time.
- Not exactly the same result: within a ten-millionth of a sample over 10 million outputs.
