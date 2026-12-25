# Short runs into padded output

Problem: Append many short runs of bytes, each with its own length, to one output.

Search words: memcpy, small copy, wild copy

## Versions

- **A**: the copy routine of the library, with the exact length
- **B** `mimalloc-027` + `folly-060`: up to 32 bytes two pieces of fixed size are copied, one from the front and one from the back, which may overlap
- **C** `duckdb-102`: a switch over the length, with a copy of fixed size for each of 32 lengths
- **D** `redis-127` + `zstd-103`: runs of up to 16 bytes are copied as 16 bytes; longer ones call the routine. Not if there are no 64 spare bytes behind the input and the output.
- **E** `redis-127`: a loop copies blocks of 16 bytes until the length is reached. Not if there are no 64 spare bytes behind the input and the output.
- **F** `redis-127` + `zlibng-022`: 16 bytes are always copied, then blocks of 32 for longer runs. Not if there are no 64 spare bytes behind the input and the output.
- **G** `redis-127` + `snappy-030`: one to four blocks of 16 bytes as conditions one inside the other, without a loop. Not if there are no 64 spare bytes behind the input and the output.
- **H** `folly-082`: 64 bytes are always copied. Not if there are no 64 spare bytes behind the input and the output.
- **I** `redis-127`: 32 bytes are always copied, and 64 if the run is longer than 32. Not if there are no 64 spare bytes behind the input and the output.

## Go straight to

- size: 1 to 16 bytes: **D** (`redis-127` + `zstd-103`). Gain over A 5.8-14x, B 1.33-8.3x, C 3.3-13x, E 3.7-3.8x, F 1.00-1.02x, G 1.04-1.09x, H 5.5-5.8x, I 1.40-1.50x.
  - If there are no 64 spare bytes behind the input and the output: **B** (`mimalloc-027` + `folly-060`). Gain over A 1.62-4.4x, C 1.58-2.5x.
- size: mostly up to 16 or up to 32 bytes, a few longer: **I** (`redis-127`). Gain over A 6.3-8.8x, B 4.4-6.5x, C 6.1-10x, D 1.27-5.5x, E 2.1-2.7x, F 1.13-5.0x, G 1.38-4.5x, H 2.5-4.2x.
  - If there are no 64 spare bytes behind the input and the output: **B** (`mimalloc-027` + `folly-060`). Gain over A 1.30-1.49x, C 1.37-1.57x.
- size: 1 to 64 bytes, all lengths alike: **H** (`folly-082`). Gain over A 1.42-2.1x, B 1.48-1.94x, C 2.1-2.6x, D 1.45-1.68x, E 1.62-1.83x, F 1.23-1.49x, G 1.45-1.67x, I 0.92-1.24x.
  - If there are no 64 spare bytes behind the input and the output: **A**. Gain over B 0.93-1.05x, C 1.26-1.46x.
- size: 50 to 400 bytes: **F** (`redis-127` + `zlibng-022`). Gain over A 1.07-1.24x, B 1.09-1.27x, C 1.08-1.26x, D 1.08-1.26x, E 1.16-1.35x, G 1.07-1.25x, H 1.10-1.29x, I 1.08-1.25x.
  - If there are no 64 spare bytes behind the input and the output: **A**. Gain over B 1.02x, C 1.01x.
- size: 1,000 bytes and more: **A**. Gain over B 0.99-1.01x, C 1.00-1.01x, D 1.00-1.01x, E 1.00-1.01x, F 1.14-1.22x, G 1.00-1.01x, H 0.98-1.01x, I 1.00-1.01x.
- Anything else: **B** (`mimalloc-027` + `folly-060`), the best over all measured cases without special needs. Gain over A 0.95-4.4x.

## Notes

- See the path `decode-short-runs` for packed runs of values.
- Runs above 32 bytes go to the routine of A in B and C, runs above 64 bytes in G, H and I.
- D to I write behind the end of a run. The next run must be written after it, and the last ones need the spare bytes or an exact copy.
- D to I also read behind the end of the input, and what stands there gets into the spare bytes: clear them if the buffer goes to others.
- Runs must not overlap their target.
- The input was in the cache (64 KB). Input from memory was not measured.
