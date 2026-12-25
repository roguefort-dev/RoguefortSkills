# Keys of one length compared

Problem: Compare stored keys with wanted ones, where all keys of a table have the same length, known when the table is made.

Search words: memcmp, fixed-width, specialization, template

## Versions

- **A**: byte after byte, left at the first difference
- **B**: the comparison of the library, with the length as a number at run time
- **C** `haproxy-091` + `pcsx2-067`: one function for all lengths: words of 8 bytes, left at the first difference; the last word overlaps the one before
- **D** `pcsx2-018`: a function for exactly this length behind a pointer; 16 bytes at a time, left at the first difference. Not if the lengths that can occur are not known when the program is compiled.
- **E** `duckdb-102`: a function for exactly this length behind a pointer; words of 8 bytes, all differences joined with OR and tested once. Not if the lengths that can occur are not known when the program is compiled.
- **F** `duckdb-102`: the same with vectors of 16 bytes. Not if the lengths that can occur are not known when the program is compiled.
- **G** `duckdb-102`: the whole loop over the keys is compiled for each length and chosen once; words of 8 bytes, differences joined. Not if the loop over the keys cannot be compiled once for each length. Not if the lengths that can occur are not known when the program is compiled.
- **H** `duckdb-102`: the same with vectors of 16 bytes. Not if the loop over the keys cannot be compiled once for each length. Not if the lengths that can occur are not known when the program is compiled.

## Go straight to

- size: keys of 6 to 12 bytes: **G** (`duckdb-102`). Gain over A 2.1-17x, B 3.6-15x, C 0.74-4.5x, E 1.00-4.8x. Slower than C in "6 bytes, half differ at the end" (compiled with AVX-512).
  - If the loop over the keys cannot be compiled once for each length: **C** (`haproxy-091` + `pcsx2-067`). Gain over A 1.89-7.1x, B 1.73-8.6x, E 0.44-2.2x. Slower than E in "12 bytes, half differ" (compiled with AVX-512).
- size: keys of 16 to 64 bytes: **H** (`duckdb-102`). Gain over A 7.6-22x, B 2.0-9.7x, C 1.48-6.0x, D 1.97-6.4x, E 1.56-2.8x, F 1.55-2.8x, G 0.97-3.7x.
  - If the loop over the keys cannot be compiled once for each length: **F** (`duckdb-102`). Gain over A 3.2-14x, B 1.27-4.7x, C 0.60-3.6x, D 1.00-3.6x, E 0.89-1.13x. Slower than C in "16 bytes, half differ at the end" (compiled for plain x86-64), E in "20 bytes, 1 in 32 differs" (compiled with AVX-512).
    - If the lengths that can occur are not known when the program is compiled: **C** (`haproxy-091` + `pcsx2-067`). Gain over A 2.0-8.4x, B 0.71-5.1x. Slower than B in "64 bytes, 1 in 32 differs" (compiled for plain x86-64).
- size: keys of about 128 bytes:
  - Compiled for plain x86-64: **F** (`duckdb-102`). Gain over A 14-18x, B 1.15-2.7x, C 2.4-3.0x, D 1.29-2.8x, E 1.08x, G 0.93-0.94x, H 0.95x.
    - If the lengths that can occur are not known when the program is compiled: **B**. Gain over A 5.1-15x, C 0.90-2.1x.
  - Compiled with AVX-512 allowed: **E** (`duckdb-102`). Gain over A 18-21x, B 1.89-4.5x, C 4.3-5.5x, D 1.84-4.3x, F 1.38-1.39x, G 5.0-5.1x, H 1.32x.
    - If the lengths that can occur are not known when the program is compiled: **B**. Gain over A 4.0-10x, C 0.96-2.3x.
- Anything else: **C** (`haproxy-091` + `pcsx2-067`), the best over all measured cases without special needs. Gain over A 1.89-8.4x.

## Notes

- See the path `short-compare-behind-a-pointer` if there is only one length, 16 bytes, and the question is whether a call pays.
- See the path `equality-of-secret-bytes` if a key is secret: the versions that leave early tell by their time where it differs.
- Below 16 bytes the versions with vectors are the ones with words.
- Compare exactly the bytes of the key: padding between fields must be set to zero, and floats have two zeros and several NaN.
- D to H need keys of 4 bytes or more, C goes byte by byte below that. From 4 to 7 bytes all of them take two words of 4 bytes that overlap.
