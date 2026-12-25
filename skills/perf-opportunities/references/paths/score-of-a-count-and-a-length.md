# Score of a count and a length

Problem: Score each entry of a list from how often a word occurs in a document and from the length of the document.

Search words: bm25, term frequency, inverted index

## Versions

- **A**: the whole formula for each entry, with the length as a 4-byte number
- **B** `mimalloc-031`: the length is stored in one byte (its highest bit and the three bits behind it) and decoded for the whole formula. Not exact.
- **C** `mimalloc-031` + `faiss-017`: the same, but the parts of the formula that depend only on the query are computed once. Not exact.
- **D** `mimalloc-031` + `dav1d-019`: each query makes a table of 256 factors, one for each length code; entry by entry. Not exact.
- **E** `mimalloc-031` + `dav1d-019`: the same table; the factors of 128 entries are fetched into an array first, then a loop computes the 128 scores. Not exact.
- **F** `faiss-017`: lengths of 4 bytes; the parts that depend only on the query are computed once; the lengths of 128 entries are fetched into an array first, then a loop computes the 128 scores
- **G** `mimalloc-031` + `dav1d-019`: each query makes a table of finished scores for each length code and each count below 16. Not exact.

## Go straight to

- size: 1,000 documents, so all lengths lie in the processor cache: **F** (`faiss-017`). Gain over A 3.2-4.5x, B 4.9-7.0x, C 4.6-6.2x, D 1.93-4.8x, E 1.13-4.5x, G 4.2-39x.
- size: 8 million documents; use: about 128 entries for each query: **F** (`faiss-017`). Gain over A 1.91-1.99x, B 2.8-3.0x, C 2.7x, D 1.55-2.8x, E 1.11-2.7x, G 14-20x.
- size: 8 million documents; use: 4,096 entries or more for each query: **E** (`mimalloc-031` + `dav1d-019`). Gain over A 2.8-3.1x, B 4.0-4.6x, C 3.7-4.2x, D 1.48-1.60x, F 1.31-1.45x, G 3.5-4.3x.
  - If the result must be exact: **F** (`faiss-017`). Gain over A 2.1-2.2x.
- Anything else: **F** (`faiss-017`), the best over all measured cases without special needs. Gain over A 1.91-4.5x.

## Notes

- The tables are made again for each query: 256 entries for D and E, 4,096 for G. Their cost is in the times.
- The loops over 128 entries need a second loop for a last block that is shorter; it was not timed.
- Lengths in one byte also need a quarter of the memory.
- Not exactly the same result: within the rounding of the lengths: a length in one byte is exact up to 40 and at most an eighth too small above; with the same lengths all versions agree to a few millionths.
