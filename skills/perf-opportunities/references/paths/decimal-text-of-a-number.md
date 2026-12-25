# Decimal text of a number

Problem: Print unsigned whole numbers in decimal.

Search words: itoa, integer to string, digits

## Versions

- **A**: one division by ten for each digit into a small buffer, then the digits are copied in reverse
- **B** `ripgrep-033`: one division for each digit, the buffer is filled from its end and copied in one piece
- **C** `sqlite-124`: two digits for each division from a table of pairs, buffer filled from its end
- **D** `duckdb-104`: the length is found first, then pairs of digits are written in place
- **E** `folly-040`: the length first, then three digits for each division from a table of 4,000 bytes
- **F** `folly-040`: the length first, then four digits for each division from a table of 40,000 bytes; below 10,000 one look into the table
- **G** `fmt-048`: the number becomes a fraction with a fixed point; each multiplication by 100 gives the next two digits. Not if a number can have nine digits or more.
- **H** `abseil-056`: the eight digits are split inside one 64-bit word by multiplications, without a table. Not if a number can have nine digits or more.
- **I** `luajit-072`: groups of four digits, each digit taken from the front by a multiplication and a shift. Not if a number can have nine digits or more.

## Go straight to

- shape: 5 to 8 digits, or lengths from 1 to 8 mixed: **H** (`abseil-056`). Gain over A 2.1-2.7x, B 2.1-2.9x, C 1.62-3.3x, D 1.00-2.8x, E 1.34-5.3x, F 1.00-5.9x, G 1.10-1.82x, I 1.31-3.5x.
  - If a number can have nine digits or more: **D** (`duckdb-104`). Gain over A 0.86-2.4x, B 1.00-2.1x, C 1.19-1.68x, E 1.13-2.7x, F 0.87-3.4x. Slower than A in "32 bits, 1 to 8 digits, 64 numbers, table out of cache: ns per number" (compiled with AVX-512), F in "32 bits, 1 to 8 digits, 65536 numbers: ns per number" (compiled for plain x86-64).
- shape: up to 4 digits; use: many numbers one after the other: **F** (`folly-040`). Gain over A 1.47-4.5x, B 2.7-3.8x, C 2.6-3.3x, D 1.04-1.41x, E 2.1-2.5x, G 2.2-2.5x, H 1.85-2.2x, I 1.97-2.3x.
- shape: up to 4 digits; use: a few numbers now and then, so that tables are not in the cache: **H** (`abseil-056`). Gain over A 0.95-2.0x, B 1.35-1.82x, C 1.87-2.3x, D 1.06-1.42x, E 2.0-4.6x, F 1.17-3.1x, G 1.75-1.96x, I 0.94-1.11x.
  - If a number can have nine digits or more:
    - Compiled for plain x86-64: **A**. Gain over B 1.45-1.64x, C 1.81-2.0x, D 1.11-1.13x, E 2.6-3.7x, F 1.37-2.5x.
    - Compiled with AVX-512 allowed: **D** (`duckdb-104`). Gain over A 1.68-1.70x, B 1.24-1.29x, C 1.62-1.70x, E 1.83-3.3x, F 1.06-2.2x.
- shape: 9 to 20 digits: **F** (`folly-040`). Gain over A 1.51-2.1x, B 1.57-2.1x, C 1.14-1.37x, D 0.97-1.52x, E 1.03-1.19x.
- Anything else: **F** (`folly-040`), the best over all measured cases without special needs. Gain over A 0.40-4.5x. Slower than A in "32 bits, 8 digits, 64 numbers, table out of cache: ns per number" (compiled for plain x86-64).

## Notes

- See the path `text-of-a-number-with-few-decimals` if the numbers are floats with a fixed number of decimals.
- F, G and H write 4 or 8 bytes at once, also for a short number: leave room behind the text.
- Print the sign of a negative number first, then its magnitude as an unsigned number.
