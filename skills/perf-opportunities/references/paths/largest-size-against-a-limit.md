# Largest size against a limit

Problem: Tell whether any number of a list, taken modulo m, is as far from zero as a limit or farther.

Search words: norm check, constant time, barrier

## Versions

- **A**: the largest size is worked out, then compared with the limit
- **B**: the same with masks and barriers, so that the compiler makes no branches
- **C** `boringssl-075`: for each number two differences whose sign shows whether it is too large, joined with OR
- **D** `boringssl-075` + `sqlite-110`: one unsigned range test for each number, joined with OR
- **E** `sqlite-110`: the range test, and the loop ends at the first number that is too large. Its time depends on the input: not for secrets.
- **F** `memchr-021` + `sqlite-110`: range tests joined for blocks of 32 numbers, one branch for each block. Its time depends on the input: not for secrets.
- **G** `memchr-021` + `sqlite-110`: the same with blocks of 128 numbers. Its time depends on the input: not for secrets.

## Go straight to

- size: lists of hundreds or thousands of numbers:
  - Compiled for plain x86-64: **F** (`memchr-021` + `sqlite-110`). Gain over A 2.9-4.1x, B 32-48x, C 1.03-1.48x, D 1.16-1.66x, E 4.6-7.4x, G 1.10-1.60x.
    - If the input is secret: **C** (`boringssl-075`). Gain over A 2.8-2.9x, B 31-35x, D 1.08-1.13x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 26x, C 1.00-1.06x, D 1.19-1.40x, E 6.7-13x, F 0.91-1.12x, G 0.78-1.00x. Slower than G in "1536 numbers, one in the middle" (compiled with AVX-512).
- size: lists of a million numbers: **F** (`memchr-021` + `sqlite-110`). Gain over A 0.99-7.5x, B 27-90x, C 0.99-2.5x, D 1.16-2.7x, E 7.8-14x, G 0.98-1.28x.
  - If the input is secret: **C** (`boringssl-075`). Gain over A 1.00-3.0x, B 27-36x, D 1.07-1.17x.
- Anything else: **C** (`boringssl-075`), the best over all measured cases without special needs. Gain over A 0.94-3.0x.

## Notes

- See the path `characters-of-a-set-in-16-bit-text` if characters of a small set are searched in a text.
- A version that stops early shows by its time where the first number that is too large stands.
- The compiler may turn A, C and D into code with branches; if the numbers are secret, look at the machine code.
