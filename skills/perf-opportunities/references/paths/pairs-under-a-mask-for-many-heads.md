# Pairs under a mask for many heads

Problem: Several heads each go over all pairs of N queries and N keys in a kernel, and a mask of N x N words, the same for all heads, says which pairs count.

Search words: attention mask, causal, bitmap, transformer

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each lane loads the word of each pair and tests it
- **B**: no test: each product is multiplied by the word of the mask
- **C**: each lane loads the 64 words of a block of its row first and skips the block if none is set
- **D** `filament-101`: a first dispatch marks each block of 64 x 64 pairs as hidden, visible or mixed; the heads test single pairs only in mixed blocks
- **E** `polars-116`: a first dispatch packs the mask into bits; the heads skip empty words, take full words without a test and test each bit of the others
- **F** `polars-116`: the same, but in the other words firstTrailingBit goes from one set bit to the next

## Go straight to

- size: any: **F** (`polars-116`). Gain over A 2.7-42x, B 1.68-15x, C 3.0-29x, D 1.33-19x, E 0.96-2.0x.

## Notes

- See the path `sum-under-a-mask-word` if the processor adds up values under a mask.
- See the path `few-kept-keys-for-many-queries` if the mask keeps the same few keys for many queries.
- The mask was new in every run, so the first dispatch belongs to the times of D to F. If the mask stays the same, it is needed only once.
- In B a hidden pair must hold a finite number, because infinity times zero is not a number.
