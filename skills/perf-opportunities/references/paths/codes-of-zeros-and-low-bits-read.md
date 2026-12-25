# Codes of zeros and low bits read

Problem: Read numbers that are stored as a run of zeros, a one and k low bits (Rice codes), highest bit first.

Search words: golomb, unary, bit reader, clz, entropy

## Versions

- **A**: a reader object gives one bit for each call
- **B** `ppsspp-084`: the zeros one by one, the k low bits as one field
- **C** `jemalloc-078` + `ppsspp-084`: the zeros are counted with one instruction, then the field; a call for each part
- **D** `highway-029` + `clickhouse-050` + `jemalloc-078`: the bits lie in a local word, filled up by 4 bytes when fewer than 32 are left; the largest allowed run of zeros is worked out before the loop; the last bytes go through a slower loop with all tests
- **E** `highway-029` + `jemalloc-078`: the same, but each value is made in 64 bits and tested for overflow
- **F** `zlibng-060` + `zstd-114` + `highway-029` + `clickhouse-050` + `jemalloc-078`: the local word is filled up with one load of 8 bytes for each value, then one test whether the whole code is in it
- **G** `ffmpeg-257` + `highway-029` + `clickhouse-050` + `jemalloc-078`: only the bit position is kept; one load of 8 bytes at that place for each value
- **H** `netty-164` + `ffmpeg-257`: the next 10 bits lead into a table that gives up to four whole values at once. Not if k can be above 6.

## Go straight to

- size: codes of about 3 bits (k = 1): **H** (`netty-164` + `ffmpeg-257`). Gain over A 6.2-6.9x, B 6.9-7.3x, C 3.2-3.3x, D 1.39-1.81x, E 1.57-1.90x, F 1.41-1.75x, G 1.86-1.92x.
  - If k can be above 6:
    - Compiled for plain x86-64: **E** (`highway-029` + `jemalloc-078`). Gain over A 3.6x, B 3.8x, C 1.71x, D 0.95x, F 0.92x, G 1.01x.
    - Compiled with AVX-512 allowed: **D** (`highway-029` + `clickhouse-050` + `jemalloc-078`). Gain over A 4.4x, B 4.9x, C 2.3x, E 1.13x, F 1.01x, G 1.34x.
- size: codes of 6 bits or more (k = 4 and above): **F** (`zlibng-060` + `zstd-114` + `highway-029` + `clickhouse-050` + `jemalloc-078`). Gain over A 5.9-12x, B 4.3-10x, C 1.58-2.3x, D 1.05-1.72x, E 1.11-1.72x, G 1.10-1.38x, H 1.44-1.90x.
- Anything else: **F** (`zlibng-060` + `zstd-114` + `highway-029` + `clickhouse-050` + `jemalloc-078`), the best over all measured cases without special needs. Gain over A 4.0-12x.

## Notes

- See the path `codes-of-up-to-12-bits` if the widths of the codes are known before.
- See the path `codes-of-zeros-and-low-bits-written` if the codes are written.
- The slower loop at the end must also find data that end too early.
- The table of H depends on k: make one for each k that occurs, and keep them.
- A code longer than the loaded word (many zeros) needs its own slower way in every fast version.
