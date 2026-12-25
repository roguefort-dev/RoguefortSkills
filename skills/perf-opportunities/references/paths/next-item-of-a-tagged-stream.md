# Next item of a tagged stream

Problem: Step from item to item in a compressed stream (as in Snappy) in which a tag byte gives the kind and the length of each item.

Search words: decompress, branchless

## Versions

- **A**: the size of each item comes from a table with 256 entries, one for each tag
- **B** `libdeflate-040`: a branch for each of the four kinds
- **C**: a branch for literals; the size of the other kinds comes from a table of four bytes in memory
- **D** `fmt-021`: the same, but the four sizes are bytes of one constant, which is shifted
- **E** `snappy-040`: the rare kind with four bytes behind the tag has a branch of its own; for the other copies the kind itself is the size
- **F** `snappy-040` + `snappy-039`: the same, and the next tag is shifted out of the word that is already loaded
- **G** `snappy-040` + `zstd-081`: the next place is chosen between literal and copy by a conditional move, then one load reads the next tag
- **H** `snappy-040` + `haproxy-140`: the next tag is loaded from both places, then one of them is selected
- **I** `snappy-040` + `haproxy-140`: the same, with a barrier so that the compiler keeps both loads
- **J** `snappy-040` + `haproxy-140` + `zstd-081`: the same, with a barrier for both loads and for the conditional move
- **K** `snappy-040` + `snappy-081`: one size is selected first and then added to the place

## Go straight to

- shape: literals and copies mixed; hits: the rare kind is absent or 1 item in 100: **G** (`snappy-040` + `zstd-081`). Gain over A 1.01-1.18x, B 1.68-2.5x, C 1.63-1.89x, D 1.53-1.84x, E 1.43-1.87x, F 1.27-1.77x, H 1.34-1.91x, I 1.27-1.72x, J 0.91-1.03x, K 1.00-1.11x.
- shape: almost only copies, or literals and copies in a fixed turn: **F** (`snappy-040` + `snappy-039`). Gain over A 1.03-2.2x, B 1.20-4.6x, C 1.39-2.5x, D 1.30-2.2x, E 1.15-1.48x, G 1.33-2.1x, H 1.24-1.77x, I 1.13-1.74x, J 1.28-2.2x, K 1.36-2.3x.
- hits: the rare kind is 1 item in 4: **A**. Gain over B 2.6x, C 1.69-1.73x, D 1.62-1.69x, E 1.91-1.92x, F 1.79-1.83x, G 1.29-1.37x, H 2.0x, I 1.77-1.84x, J 1.27-1.41x, K 1.35-1.37x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- F, H, I and J read bytes behind the current item, up to 64 of them. Stop a little before the end of the input and finish with A or B.
