# Bits each small number needs

Problem: Find for each number below 4,096 in an array of 16-bit numbers how many bits it needs (0 for 0).

Search words: bit width, leading zeros, clz, pshufb

## Versions

- **A**: a loop that shifts to the right until nothing is left
- **B** `jpegturbo-033`: a table with an entry for each of the 4,096 numbers
- **C** `jpegturbo-033`: the instruction that counts leading zeros, one number at a time
- **D**: the same instruction in a plain loop that the compiler may turn into lanes
- **E** `ffmpeg-128`: the numbers are widened, turned into 32-bit floats, and their exponents are read. Needs AVX2.
- **F** `highway-024`: three shuffles as tables for the three half bytes, joined by a maximum. Needs AVX2.

## Go straight to

- size: arrays of some thousand numbers or more: **F** (`highway-024`). Gain over A 121-148x, B 5.5-11x, C 8.4-16x, D 0.95-5.5x, E 1.22-1.39x.
  - On a processor without AVX2: **D**. Gain over A 27x, B 1.94-1.96x, C 2.9x.
- size: a few dozen numbers at a time: **D**. Gain over A 6.6-11x, B 1.75-2.6x, C 2.3-2.9x, E 1.08-1.14x, F 1.11-1.19x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 6.6-136x.

## Notes

- See the path `bits-each-number-needs` if the numbers may be 4,096 or more.
- B and F are wrong for numbers of 4,096 or more; the others hold for all 16-bit numbers.
- The time of A and the places that B reads depend on the numbers: not for secrets.
- In some languages the instruction that counts leading zeros has no defined result for 0: treat 0 apart there.
