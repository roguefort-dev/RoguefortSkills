# Rotation factors from a table

Problem: Read the cosine and sine of i/n of a turn from tables, as a Fourier transform does.

Search words: fft, twiddle, symmetry, octant, quarter wave

## Versions

- **A**: two tables with all n cosines and all n sines
- **B** `pffft-005`: one table with n sines and a quarter more; the cosine is read a quarter further on. Not if n cannot be divided by 4.
- **C** `opus-023`: two tables for half a turn; for an index behind the middle a test reads n - i and changes the sign of the sine
- **D** `opus-023`: the same tables, with the index and the sign computed without a test
- **E** `opus-023`: the same tables, read in order by two loops: up to the middle, and back. Not if n is odd.
- **F** `opus-023`: one table of sines for a quarter of a turn; index and sign of both values are computed. Not if n cannot be divided by 4.

## Go straight to

- use: time counts: **A**. Gain over B 0.95-1.08x, C 1.11-5.2x, D 0.98-5.8x, E 2.0-3.7x, F 1.17-11x.
- use: the bytes of the tables count (fewest bytes): **F** (`opus-023`). Gain over A 7.9-8.0x, B 4.9-5.0x, C 4.0x, D 4.0x, E 4.0x.
  - If n cannot be divided by 4: **C** (`opus-023`). Gain over A 1.98-2.0x, D 1.00x, E 1.00x.

## Notes

- B is as fast as A and needs five eighths of its bytes, so take it if you build the tables anew and n can be divided by 4.
- C, D and E need about half the bytes of A. C and D have the same tables: C is better if the indices rise, D if they come at random.
- The tables here were made from the same values. Tables from a call for each entry can differ in the last bit.
- The rest of the work was one complex product for each factor. In a transform that does more, the differences are smaller.
