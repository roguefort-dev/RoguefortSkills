# Quotient compared with listed values

Problem: Test whether x / z modulo a large prime is one of a few listed values.

Search words: projective, modular inverse, ecdsa, cross-multiply, verify

## Versions

- **A**: the inverse of z as a power, one product, then a comparison with each value
- **B** `boringssl-062`: the same with an inverse that works on the low words. Its time depends on the input: not for secrets.
- **C** `boringssl-009`: one inverse for 16 quotients, then the comparisons. Not if the quotients come one at a time.
- **D** `ffmpeg-117`: no inverse: x is compared with c times z for each listed value c

## Go straight to

- size: up to about 8 listed values: **D** (`ffmpeg-117`). Gain over A 17-92x, B 5.9-34x, C 1.48-7.8x.
- size: 32 listed values or more: **C** (`boringssl-009`). Gain over A 6.5-11x, B 2.9-4.2x, D 2.1-27x.
  - If the quotients come one at a time: **B** (`boringssl-062`). Gain over A 2.2-2.9x, D 0.50-8.7x. Slower than D in "32 values" (compiled for plain x86-64).
    - If the input is secret:
      - Compiled for plain x86-64: **D** (`ffmpeg-117`). Gain over A 0.66-5.0x. Slower than A in "256 values" (compiled for plain x86-64).
      - Compiled with AVX-512 allowed: **A**. Gain over D 0.42-3.2x. Slower than D in "32 values" (compiled with AVX-512).
- Anything else: **D** (`ffmpeg-117`), the best over all measured cases without special needs. Gain over A 0.31-92x. Slower than A in "256 values" (compiled with AVX-512).

## Notes

- See the path `inverses-modulo-a-prime` if the inverse itself is needed.
- z must not be zero, or the test with products says yes for x = 0; with one inverse for 16 quotients (C) a single z = 0 spoils the whole group.
