# Noise added to rows

Problem: Add random noise to rows of floats.

Search words: dither, rng, xorshift, random number

## Versions

- **A**: one generator; each number is converted to a float and scaled
- **B** `luajit-071`: one generator; random bits are put straight into the digits of a float between 1 and 2
- **C** `highway-080` + `luajit-071`: four generators side by side in plain arrays, so that the compiler can use vectors
- **D** `highway-080`: a generator for each lane of a vector; the numbers are converted and scaled. Needs AVX2.
- **E** `highway-080` + `luajit-071`: a generator for each lane, and random bits put straight into the digits. Needs AVX2.
- **F** `ffmpeg-007`: each number is the sum of two older outputs of the same generator, kept in a small ring
- **G** `ffmpeg-007`: the same sum for 8 numbers at a time. Needs AVX2.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **G** (`ffmpeg-007`). Gain over A 3.7-4.5x, B 3.1-3.8x, C 2.9-3.6x, D 1.04-1.27x, E 1.03-1.18x, F 4.9-6.0x.
    - On a processor without AVX2: **B** (`luajit-071`). Gain over A 1.17-1.20x, C 0.92-0.96x, F 1.57-1.60x.
  - Compiled with AVX-512 allowed: **E** (`highway-080` + `luajit-071`). Gain over A 3.3-3.6x, B 3.0-3.4x, C 1.46-2.1x, D 1.20-1.24x, F 5.9-6.5x, G 1.16-1.17x.

## Notes

- See the path `start-of-random-lanes` if the question is how the lanes get their first states.
- See the path `repeating-pattern-added-to-rows` if a fixed pattern is good enough.
- See the path `random-words-from-a-block-generator` if nobody may be able to foretell the numbers.
- Not for keys or other secrets.
- C, D, E and G make 8 numbers at a time, A and B two. Treat the rest of a row apart.
- In F and G each number depends on two older ones. This is enough for noise, but not for simulations.
- Not exactly the same result: within other random numbers of the same spread.
