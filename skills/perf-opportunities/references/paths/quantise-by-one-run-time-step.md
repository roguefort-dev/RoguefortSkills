# Quantise by one run time step

Problem: Add an offset to the magnitude of signed 16-bit numbers, divide by one step that is only known at run time, and put the sign back.

Search words: quantization, dead zone, reciprocal, encoder

## Versions

- **A**: a whole-number division for each number
- **B** `liquiddsp-036`: turned into a float, times 1 / step, plus a small number, cut to a whole number. Not if the step is 1 or above 256, or magnitude plus offset, times the step, can reach 65,536.
- **C** `mimalloc-028`: times 2^64 / step in 128 bits, the upper half is the result
- **D** `mgba-157`: times 2^20 / step in 32 bits, then a shift by 20. Not if the step is 1 or above 256, or magnitude plus offset, times the step, can reach 65,536.
- **E** `x264-055`: magnitude plus offset in 16 bits, times a 16-bit factor, the upper half of the product is the result. Not if the step is 1 or above 256, or magnitude plus offset, times the step, can reach 65,536.

## Go straight to

- size: any: **E** (`x264-055`). Gain over A 14-24x, B 10-17x, C 5.9-11x, D 1.05-3.5x.
  - If the step is 1 or above 256, or magnitude plus offset, times the step, can reach 65,536: **C** (`mimalloc-028`). Gain over A 1.74-2.7x.

## Notes

- See the path `divide-by-one-run-time-number` if unsigned sums of blocks are divided.
- See the path `weights-from-average-differences` if unsigned sums are divided only to look up a weight.
- See the path `quotients-of-numbers-in-their-full-range` if the numbers have 32 bits, no sign and any value.
- Outside of the range of its condition the quotient of E can be wrong by one. Inside, E was tested for all steps and magnitudes.
- B and D were only tested for a step of 31 and magnitudes up to 2,047. D also needs a quotient below 4,096, else its product leaves 32 bits.
- C is right for all steps from 2 on; for step 1 its factor does not fit in 64 bits.
