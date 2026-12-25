# True bytes counted

Problem: Count the bytes that are not 0 in a list of flags.

Search words: popcount, swar, movemask, psadbw, byte count

## Versions

- **A**: a branch for each flag
- **B**: the result of the comparison is added to a 64-bit counter; the compiler makes the lanes
- **C** `rocksdb-131`: 24 flags are added up as 32-bit words, then the four parts are joined; a slow way takes over if another value than 0 and 1 is seen. Not if the bytes can hold other values than 0 and 1 often.
- **D** `rocksdb-131`: 248 flags are added up as 64-bit words, with the same slow way. Not if the bytes can hold other values than 0 and 1 often.
- **E** `rocksdb-131`: 64-bit words, where every byte is first turned into 0 or 1
- **F**: the comparison is added to a 32-bit counter
- **G** `highway-073`: 8-bit counters in lanes for up to 255 rounds, then these are added up; written as a plain loop for the compiler
- **H** `highway-073`: 8-bit counters in vectors of 32 bytes for 127 rounds, then these are added up. Needs AVX2.
- **I** `rocksdb-131`: the results of each vector are added up at once. Needs AVX2.
- **J**: a mask for 64 flags, and its bits are counted. Needs AVX-512.

## Go straight to

- size: about 100 flags: **I** (`rocksdb-131`). Gain over A 54-72x, B 1.35-6.0x, C 1.80-2.4x, D 1.13-1.53x, E 1.43-1.62x, F 2.0-5.0x, G 1.39-2.1x, H 1.41-1.43x, J 1.09-1.58x.
  - On a processor without AVX2: **D** (`rocksdb-131`). Gain over A 48x, B 5.3x, C 1.59x, E 1.27x, F 4.5x, G 1.23x.
    - If the bytes can hold other values than 0 and 1 often: **G** (`highway-073`). Gain over A 39x, B 4.3x, E 1.03x, F 3.6x.
- size: about 1,000 flags or more: **J**. Gain over A 38-386x, B 2.7-42x, C 3.5-29x, D 2.1-43x, E 1.47-3.3x, F 15-28x, G 12-44x, H 0.98-1.16x, I 1.02-1.17x.
  - On a processor without AVX-512: **H** (`highway-073`). Gain over A 38-387x, B 23-42x, C 3.6-29x, D 2.2-44x, E 1.85-3.3x, F 15-27x, G 21-44x, I 0.88-1.17x. Slower than I in "1000 flags, 0 or 1, half true" (compiled for plain x86-64).
    - On a processor without AVX2: **E** (`rocksdb-131`). Gain over A 12-117x, B 11-13x, C 1.92-8.9x, D 1.08-13x, F 7.3-8.1x, G 10-13x.
- Anything else: **E** (`rocksdb-131`), the best over all measured cases without special needs. Gain over A 12-134x.

## Notes

- See the path `positions-of-true-bytes` if the places are wanted, not only the number.
- The slow way of C and D gives the right number for all values; it only takes longer.
- In E keep the compiler from joining several groups, here by an empty barrier after each group. Without it the build with AVX-512 took several times as long with 64 MB.
- With about 16 flags only A, B, D and E do what their lines say. B was the fastest of them in the build with AVX-512, and D in the one for plain x86-64.
