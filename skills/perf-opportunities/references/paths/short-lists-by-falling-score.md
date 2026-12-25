# Short lists by falling score

Problem: Put lists of up to 64 records (a 32-bit score and a 32-bit move) in falling order of the score; records with equal scores keep their order.

Search words: insertion sort, sorting network, move ordering, chess

## Versions

- **A**: the stable sort of the library
- **B** `dav1d-004`: insertion sort: each record moves back over the smaller ones
- **C** `brotli-016`: the same up to a dozen records, above that a sort with shrinking gaps over score and place
- **D** `polars-049`: records with score 0 are split off first, then the others are sorted by insertion
- **E** `polars-049`: the same, but the split writes each record to both sides and moves only the counters, without a branch
- **F** `wgn-004`: for each pair a comparison adds one to the place of the loser; then each record goes to its place
- **G** `highway-006`: insertion sort of one number for each record that holds score and place. Not if a score can be 2^25 or more above or below 0.
- **H** `stockfish-095`: for each record 8 scores at a time are compared to count its place. Needs AVX2.
- **I** `highway-070`: score and place in one number; columns of a small grid are sorted in registers, then merged. Needs AVX2. Not if a score can be 2^25 or more above or below 0.
- **J** `stockfish-095`: for each record 16 scores at a time are compared to count its place. Needs AVX-512.
- **K** `stockfish-096`: the first 16 records are sorted in registers, each put in with one compare and one move of lanes; the rest is put in by insertion. Needs AVX-512.
- **L** `highway-006` + `embree-044` + `kfr-021`: score and place in one number, sorted by a fixed network of minimum and maximum. Needs AVX-512. Not if a score can be 2^25 or more above or below 0.
- **M** `highway-006` + `embree-044` + `kfr-021` + `postgresql-129`: the same, but very short lists are sorted by insertion before. Needs AVX-512. Not if a score can be 2^25 or more above or below 0.

## Go straight to

- size: mostly 0 to 3 records: **K** (`stockfish-096`). Gain over A 1.07-1.18x, B 1.09-1.20x, C 1.32-1.43x, D 1.65-2.2x, E 1.48-2.0x, F 1.54-1.70x, G 1.46-1.70x, H 1.06-1.12x, I 3.3-3.7x, J 1.02-1.14x, L 2.3-3.9x, M 1.36-1.71x.
  - On a processor without AVX-512: **A**. Gain over B 1.02x, C 1.21-1.24x, D 1.87-1.90x, E 1.67-1.72x, F 1.32-1.53x, G 1.31-1.37x, H 0.90-1.00x, I 3.0-3.1x.
- size: 2 to 16 records; shape: scores differ, or some are 0: **J** (`stockfish-095`). Gain over A 1.65-2.1x, B 1.74-2.3x, C 2.4-2.9x, D 1.94-3.3x, E 1.48-2.8x, F 1.57-1.70x, G 2.1-2.6x, H 1.06-1.10x, I 4.3-5.2x, K 1.13-1.23x, L 1.39-2.6x, M 1.36-2.5x.
  - On a processor without AVX-512: **H** (`stockfish-095`). Gain over A 1.74-2.0x, B 1.86-2.1x, C 2.5-2.7x, D 2.1-3.1x, E 1.60-2.6x, F 1.57-1.58x, G 2.2-2.5x, I 4.6-4.9x.
    - On a processor without AVX2: **F** (`wgn-004`). Gain over A 1.11-1.26x, B 1.18-1.34x, C 1.57-1.72x, D 1.36-1.97x, E 1.02-1.64x, G 1.39-1.55x.
- size: 2 to 16 records; order: nearly sorted, or nine in ten scores are 0: **A**. Gain over B 1.04-1.09x, C 1.58-1.59x, D 1.30-1.72x, E 1.34-1.86x, F 1.93-2.6x, G 1.40-1.61x, H 1.17-1.48x, I 4.1-5.3x, J 1.10-1.37x, K 1.33-1.54x, L 1.70-3.2x, M 1.67-3.1x.
- size: 20 to 64 records; shape: scores differ, or some are 0: **J** (`stockfish-095`). Gain over A 2.1-2.8x, B 2.4-4.0x, C 4.7-6.1x, D 1.59-3.8x, E 1.21-3.1x, F 1.42-2.3x, G 2.3-4.0x, H 1.28-1.87x, I 2.5-5.4x, K 2.3-3.4x, L 0.91-1.84x, M 0.92-1.85x.
  - On a processor without AVX-512: **H** (`stockfish-095`). Gain over A 1.48-2.1x, B 1.76-2.5x, C 3.4-4.3x, D 1.09-2.9x, E 0.79-2.4x, F 1.30-1.46x, G 1.81-2.6x, I 2.5-4.2x. Slower than E in "64 records, 60% zero" (compiled for plain x86-64).
    - On a processor without AVX2: **F** (`wgn-004`). Gain over A 1.14-1.43x, B 1.35-1.78x, C 2.6-3.0x, D 0.83-2.0x, E 0.61-1.67x, G 1.39-1.83x. Slower than D in "64 records, 60% zero" (compiled for plain x86-64), E in "64 records, 60% zero" (compiled for plain x86-64).
- size: 20 to 64 records; shape: nine in ten scores are 0: **E** (`polars-049`). Gain over A 1.85-2.8x, B 1.14-1.70x, C 3.7-6.0x, D 1.06-1.12x, F 1.95-3.6x, G 1.46-1.99x, H 1.51-3.5x, I 4.2-5.3x, J 1.18-1.86x, K 1.62-1.92x, L 1.69-2.1x, M 1.69-2.1x.
- size: 20 to 64 records; order: nearly sorted: **B** (`dav1d-004`). Gain over A 1.55-1.76x, C 3.0-3.3x, D 1.22-1.31x, E 1.29-1.41x, F 1.84-2.4x, G 1.16-1.37x, H 1.42-2.4x, I 3.1-4.3x, J 1.08-1.29x, K 1.26-1.57x, L 1.18-2.0x, M 1.19-2.0x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `sort-few-small-items` if there are never more than 8 items, a float key and rising order.
- See the path `visit-hit-children` if the items are the hit children of a node and come with a mask.
- C to M are written for at most 64 records and need another way for longer lists. F to H and J do work that grows with the square of the length.
- K loses a record that has the lowest possible 32-bit score, because empty lanes hold that number.
- The advantage of K for lists of 0 to 3 records is small and differs from run to run.
- For scores of which none stands out as frequent the split of D and E is only extra work.
