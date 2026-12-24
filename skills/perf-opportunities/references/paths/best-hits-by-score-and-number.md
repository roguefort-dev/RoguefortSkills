# Best hits by score and number

Problem: Keep the k best (score, number) pairs out of many.

## Versions

- **A**: a heap of pairs, compared by score and then by number
- **B** `lucene-080`: the heap starts full of losing placeholders
- **C** `faiss-106`: score and number packed into one whole number
- **D** `faiss-106` + `lucene-080`: packed key and placeholders
- **E** `faiss-106` + `lucene-110`: packed key, three children for each node
- **F** `faiss-106`: packed key, four children
- **G** `faiss-106` + `faiss-059`: packed key; a block of scores is compared with the worst kept one, only winners go on
- **H** `faiss-106` + `duckdb-095`: packed key, candidate always written
- **I** `faiss-106` + `tantivy-010`: packed key; candidates appended to a buffer of 2k that is cut at the median when full

## Go straight to

- thousands of hits or more and k of about 100 or less: **G** (`faiss-106` + `faiss-059`). Faster than A 5.4-17x, B 3.4-9.6x, C 4.4-15x, D 3.8-12x, E 3.8-13x, F 4.4-13x, H 3.1-8.7x, I 3.9-11x.
- k of about 1,000, up to 100,000 hits: **I** (`faiss-106` + `tantivy-010`). Faster than A 1.77-15x, B 3.3-9.8x, C 1.07-8.5x, D 1.97-5.5x, E 1.99-4.7x, F 1.91-6.2x, G 2.0-6.1x, H 2.3-6.4x.
- k of about 1,000, millions of hits: **G** (`faiss-106` + `faiss-059`). Faster than A 6.2-7.0x, B 3.9-4.4x, C 5.3-5.9x, D 4.6-5.0x, E 4.6-5.2x, F 4.4-5.0x, H 3.5-3.8x, I 3.6-4.1x.
- scores that rise all the time, small k: **D** (`faiss-106` + `lucene-080`). Faster than A 1.97-2.1x, B 1.78-1.95x, C 1.11x, E 1.02-1.04x, F 4.4-4.6x, G 1.6-1.66x, H 1.39-1.43x, I 1.26-1.3x.
- a few dozen hits: **I** (`faiss-106` + `tantivy-010`). Faster than A 1.55-1.8x, B 1.85-6.3x, C 1.07-1.15x, D 1.2-4.0x, E 1.18-4.0x, F 3.0-5.4x, G 1.27-4.1x, H 1.38-4.2x.

## Notes

- Invert the number in the packed key, so that the smaller number still wins among equal scores.
