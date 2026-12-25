# Symbols from an alias table

Problem: Decode symbols of an entropy coder (rANS) with an alias table: each row covers 16 slots and holds two candidates; the class of each symbol is known.

Search words: entropy coding, conditional move

## Versions

- **A**: a branch to one of the two candidates, and a branch for the refill
- **B** `zstd-081`: the same, but the refill is a select
- **C** `libjxl-037`: both candidates lie in one row and are picked with a mask
- **D** `libjxl-037` + `zstd-081`: the mask, and the refill is a select
- **E** `libjxl-037` + `zstd-081` + `rocksdb-134`: the same, and the next row is prefetched
- **F** `zstd-067` + `zstd-081`: a table with one finished entry for each slot, 16 times as large. Takes more memory.
- **G** `zstd-067` + `zstd-081` + `rocksdb-134`: the same, and the next entry is prefetched. Takes more memory.
- **H** `highway-107` + `libjxl-037` + `zstd-081`: the stream has four states that take turns; candidates picked with a mask. Not if the format of the stream is given.
- **I** `highway-107` + `zstd-067` + `zstd-081`: four states that take turns, and a finished entry for each slot. Not if the format of the stream is given. Takes more memory.
- **J** `libjxl-020` + `libjxl-037` + `zstd-081`: as D, but a region whose class has one single symbol is filled at once
- **K** `libjxl-020` + `zstd-067` + `zstd-081`: as F, but a region whose class has one single symbol is filled at once. Takes more memory.

## Go straight to

- size: 1 class; shape: few symbols, or all symbols about equally frequent: **I** (`highway-107` + `zstd-067` + `zstd-081`). Gain over A 3.0-3.3x, B 3.2x, C 2.8-3.2x, D 3.1-3.2x, E 3.1-3.2x, F 2.7-2.8x, G 2.8-2.9x, H 1.39-1.44x.
  - If the format of the stream is given: **F** (`zstd-067` + `zstd-081`). Gain over A 1.08-1.18x, B 1.15-1.18x, C 1.03-1.18x, D 1.11-1.17x, E 1.10-1.18x, G 1.03-1.04x.
    - If memory is tight: **A**. Gain over B 0.98-1.08x, C 0.95-0.99x, D 0.95-1.07x, E 0.95-1.08x.
- size: 64 classes or more, or one class for each region of 256 symbols; shape: few symbols, or all symbols about equally frequent; hits: no class with a single symbol: **H** (`highway-107` + `libjxl-037` + `zstd-081`). Gain over A 2.3-3.1x, B 2.2-3.0x, C 2.3-3.0x, D 2.2-3.0x, E 2.2-3.0x, F 4.3-11x, G 4.3-13x, I 1.56-4.4x, J 2.2-2.3x, K 4.3-4.4x.
  - If the format of the stream is given: **A**. Gain over B 0.97-1.05x, C 0.97-1.01x, D 0.95-1.03x, E 0.93-1.01x, F 1.83-3.7x, G 1.77-4.5x, J 0.96-0.97x, K 1.88-1.89x.
- shape: one class for each region of 256 symbols; hits: 2 of 3 regions have a class with a single symbol: **J** (`libjxl-020` + `libjxl-037` + `zstd-081`). Gain over A 2.2-2.3x, B 2.5-2.6x, C 2.3x, D 2.5-2.6x, E 2.5-2.6x, F 2.9x, G 2.7-2.8x, H 1.14-1.15x, I 0.99-1.00x, K 1.42-1.43x.
- size: 1 class; shape: some frequent symbols and many rare ones: **I** (`highway-107` + `zstd-067` + `zstd-081`). Gain over A 4.5-4.6x, B 4.3-4.4x, C 3.2-3.3x, D 3.1x, E 3.1-3.2x, F 2.7-2.8x, G 2.8-2.9x, H 1.39-1.42x.
  - If the format of the stream is given: **F** (`zstd-067` + `zstd-081`). Gain over A 1.65-1.67x, B 1.58x, C 1.19x, D 1.11-1.15x, E 1.11-1.17x, G 1.03-1.04x.
    - If memory is tight: **C** (`libjxl-037`). Gain over A 1.38-1.40x, B 1.33x, D 0.94-0.97x, E 0.93-0.99x.
- size: about 64 classes; shape: some frequent symbols and many rare ones: **H** (`highway-107` + `libjxl-037` + `zstd-081`). Gain over A 3.5x, B 3.3-3.4x, C 2.8x, D 2.7x, E 2.6x, F 5.0-5.1x, G 4.8-4.9x, I 1.61-1.64x.
  - If the format of the stream is given: **C** (`libjxl-037`). Gain over A 1.26x, B 1.20-1.21x, D 0.96x, E 0.92-0.93x, F 1.79-1.82x, G 1.73-1.76x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- With few symbols, or with all about equally frequent, most picks go the same way, and the branch in A costs no more than the mask. With many rare symbols both candidates come about equally often, and the mask gains.
- H and I need an encoder that writes the four states in turn.
- J and K must also do what the skipped reads would have done, here nothing: a single symbol takes no bits.
