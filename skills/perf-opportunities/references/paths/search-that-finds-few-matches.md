# Search that finds few matches

Problem: A compressor with a hash table of positions looks for an earlier equal word; how does it move on after a try without success?

Search words: lz77, acceleration, match finder, incompressible

## Versions

- **A**: each position is tried
- **B** `zstd-021`: the step is a count of the failed tries, shifted right by 5
- **C** `zstd-021`: the same, but the count grows by the step itself, so that the steps grow faster and faster
- **D** `zstd-021` + `snappy-033`: as C, but the first 16 tries, all with step 1, have a loop of their own
- **E** `zstd-021` + `snappy-033`: as D, and one load of 8 bytes serves four neighbouring tries
- **F** `zstd-021`: the step follows from the distance to the last match, shifted right by 8
- **G** `zstd-021` + `zstd-105`: as F with a shift by 7, two neighbouring positions are hashed and looked up before the first is compared
- **H** `zstd-021` + `zstd-042`: as F with a shift by 7, two positions are tried one after the other for each new step
- **I** `brotli-012`: each 13th byte is counted first; if they look random, the block is stored as it is, else each position is tried

## Go straight to

- hits: matches come soon (text, records, runs, short periods); use: speed counts: **A**. Gain over B 0.90-1.03x, C 0.87-1.08x, D 0.82-1.02x, E 0.85-1.02x, F 1.00-1.24x, G 0.98-1.15x, H 0.98-1.10x, I 1.00-3.3x. Slower than B in "text, 2 KB, ns per KB" (compiled for plain x86-64), C in "text, 2 KB, ns per KB" (compiled for plain x86-64), D in "text, 2 KB, ns per KB" (compiled for plain x86-64), E in "text, 2 KB, ns per KB" (compiled for plain x86-64).
- hits: none, or rare ones in random data; use: speed counts: **C** (`zstd-021`). Gain over A 3.2-30x, B 1.29-2.9x, D 0.93-1.00x, E 0.94-1.01x, F 1.77-4.0x, G 1.64-2.9x, H 1.58-2.7x, I 2.5-11x.
- hits: none, or rare ones in random data; use: the size of the output counts (fewest percent): **A**. Gain over B 1.00-1.03x, C 1.00-1.07x, D 1.00-1.07x, E 1.00-1.07x, F 1.00-1.03x, G 1.00-1.04x, H 1.00-1.04x, I 1.00-1.04x.
- Anything else: **C** (`zstd-021`), the best over all measured cases without special needs. Gain over A 0.93-30x.

## Notes

- See the path `positions-indexed-after-a-match` if matches are found, and the positions inside them are entered.
- I judges by the frequency of single bytes: a block of random bytes that repeats itself further on looks random too and is stored as it is.
- E reads up to 8 bytes at a try: there must be room to read behind the last one.
- I needs large blocks: in one of 2 KB the sample is too small to look random, so each position is tried after all.
- Not exactly the same result: within the size of the output: every output unpacks to the input, but a version that skips places misses some matches.
