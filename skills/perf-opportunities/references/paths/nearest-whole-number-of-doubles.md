# Nearest whole number of doubles

Problem: Round 64-bit floats to the nearest whole number; halves go to the even one.

Search words: rint, absolute value, rounding mode

## Versions

- **A**: round down, then tests of the rest and of the lowest bit
- **B**: the function of the library
- **C** `highway-049`: 2 to the power of 52 is added and taken away; large values are left alone, and the sign is put back
- **D** `highway-049`: 1.5 times 2 to the power of 52 is added and taken away; values from 2 to the power of 51 on are left alone, and the sign is put back. Not if values can lie between 2 to the power of 51 and 2 to the power of 52.
- **E** `skia-073`: converted to a whole number and back; large values are left alone, and the sign is put back
- **F** `highway-049`: the constant is added and taken away without a test for large values. Not if values can reach 2 to the power of 51, or -0 must stay -0.
- **G** `highway-049`: the constant with the sign put back, four values at a time. Needs AVX2.
- **H** `highway-049`: the same with 1.5 times 2 to the power of 52, four values at a time. Not if values can lie between 2 to the power of 51 and 2 to the power of 52. Needs AVX2.
- **I** `ffmpeg-136`: the rounding instruction, four values at a time. Needs AVX2.
- **J** `highway-049`: the constant without a test, four values at a time. Not if values can reach 2 to the power of 51, or -0 must stay -0. Needs AVX2.

## Go straight to

- use: a list; size: no value of 2 to the power of 51 or more: **J** (`highway-049`). Gain over A 1.04-70x, B 1.00-24x, C 1.00-3.9x, D 0.93-3.9x, E 1.72-9.5x, F 1.02-1.60x, G 1.02-1.85x, H 1.02-1.68x, I 1.01-1.46x.
  - If values can reach 2 to the power of 51, or -0 must stay -0:
    - Compiled for plain x86-64: **I** (`ffmpeg-136`). Gain over A 11-57x, B 4.6-17x, C 0.97-2.7x, D 0.96-2.7x, E 1.81-6.5x, G 0.89-1.35x, H 0.90-1.15x. Slower than G in "list of 2 million, numbers up to a million: ns per number" (compiled for plain x86-64), H in "list of 2 million, numbers up to a million: ns per number" (compiled for plain x86-64).
      - On a processor without AVX2: **C** (`highway-049`). Gain over A 12-25x, B 4.8-6.2x, D 0.98-0.99x, E 1.87-2.4x.
    - Compiled with AVX-512 allowed: **B**. Gain over A 1.04-2.1x, C 1.01-1.13x, D 0.94-1.06x, E 1.72-5.9x, G 1.03-1.72x, H 1.02-1.31x, I 1.01-1.28x.
- use: a list; size: some very large values:
  - Compiled for plain x86-64: **I** (`ffmpeg-136`). Gain over A 42x, B 15x, C 2.5x, D 2.5x, E 9.9x, G 1.18x, H 1.49x.
    - On a processor without AVX2: **C** (`highway-049`). Gain over A 16x, B 6.0x, D 0.98x, E 3.9x.
  - Compiled with AVX-512 allowed: **C** (`highway-049`). Gain over A 2.1x, B 1.02x, D 0.95x, E 5.4x, G 1.27x, H 1.53x, I 1.09x.
- use: each value waits for the one before: **B**. Gain over A 1.88-4.7x, C 1.68-1.78x, D 1.61-1.67x, E 2.1-2.2x.
- Anything else: **C** (`highway-049`), the best over all measured cases without special needs. Gain over A 1.02-25x.

## Notes

- See the path `floor-of-each-float` if values are rounded down, in 32 bits.
- The compiler must not be allowed to change the order of sums, or it removes the addition and the subtraction.
- The trick with the constant needs the normal rounding mode of the processor.
- Without AVX2 and with small values only, the constant without a test is the right one: the compiler makes two lanes of it on every x86-64 processor.
- The function of the library is one instruction if the build allows SSE4.1; else it is a call for each value, which stops the compiler from working on several at once.
