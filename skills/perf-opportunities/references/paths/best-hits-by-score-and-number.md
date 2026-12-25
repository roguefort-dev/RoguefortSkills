# Best hits by score and number

Problem: Keep the k best (score, number) pairs out of many.

Search words: top-k, priority queue, partial sort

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

- size: thousands of hits or more; use: k up to about 100; order: scores do not rise all the time: **G** (`faiss-106` + `faiss-059`). Gain over A 5.4-17x, B 3.4-9.6x, C 4.4-15x, D 3.8-12x, E 3.8-13x, F 4.4-13x, H 3.2-8.7x, I 3.9-11x.
- size: thousands of hits or more; use: k up to about 100; order: scores rise all the time: **D** (`faiss-106` + `lucene-080`). Gain over A 1.97-2.2x, B 1.88-1.99x, C 1.10-1.12x, E 1.02-1.05x, F 4.3-4.7x, G 1.60-1.73x, H 1.37-1.46x, I 1.25-1.37x.
- size: 2,000 to 100,000 hits; use: k of about 1,000: **I** (`faiss-106` + `tantivy-010`). Gain over A 2.7-15x, B 3.4-9.8x, C 1.47-8.3x, D 1.97-5.5x, E 2.0-4.7x, F 1.96-6.3x, G 2.1-6.1x, H 2.2-6.4x.
- size: millions of hits; use: k of about 1,000: **G** (`faiss-106` + `faiss-059`). Gain over A 6.2-7.0x, B 4.0-4.4x, C 5.4-6.0x, D 4.6-5.0x, E 4.7-5.2x, F 4.5-5.0x, H 3.5-3.8x, I 3.7-4.2x.
- size: a few dozen hits: **I** (`faiss-106` + `tantivy-010`). Gain over A 1.54-1.79x, B 1.83-6.4x, C 1.08-1.12x, D 1.19-4.1x, E 1.17-4.0x, F 3.0-5.5x, G 1.29-4.2x, H 1.37-4.2x.
- Anything else: **G** (`faiss-106` + `faiss-059`), the best over all measured cases without special needs. Gain over A 0.42-17x. Slower than A in "20 hits, random, k = 1000" (compiled for plain x86-64).

## Notes

- Invert the number in the packed key, so that the smaller number still wins among equal scores.
- A packed key orders the bits of the score: -0 comes below 0, and NaN above or below all numbers. Add 0.0 to each score and leave NaN out first.
- The number must fit into the bits below the score.
- For real-number scores make the key from the bits: set the sign bit of numbers from 0 up, invert all bits of negative ones.
- B, G and H drop a score that equals the worst kept one without a look at the number: right only if the hits come with rising numbers.
- B, D, G and H lose hits with a score of minus infinity while the heap is not full.
