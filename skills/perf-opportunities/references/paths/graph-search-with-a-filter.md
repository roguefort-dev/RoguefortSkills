# Graph search with a filter

Problem: Find the 10 nearest vectors that a filter allows, with a graph of all vectors.

Search words: hnsw, knn, brute force

## Versions

- **A**: the graph is walked, every node on the way gets a distance, and allowed ones are kept
- **B** `lucene-026`: nodes that are not allowed get no distance; their neighbours are taken in their place. Not if no more of the true results may be missed.
- **C**: all allowed vectors are gone through without the graph. Not if the filter is only a test for one vector, so that number and list of the allowed ones are not known.
- **D** `lucene-027`: as A, but after as many distances as there are allowed vectors the walk stops and C runs. Not if the filter is only a test for one vector, so that number and list of the allowed ones are not known.
- **E** `lucene-027` + `faiss-088`: the same, and the budget is tested before each distance. Not if the filter is only a test for one vector, so that number and list of the allowed ones are not known.
- **F** `faiss-089` + `lucene-026`: C if its cost, the allowed vectors times their length, is below the cost of the walk, else B. Not if the filter is only a test for one vector, so that number and list of the allowed ones are not known. Not if no more of the true results may be missed.

## Go straight to

- size: about 20,000 vectors of 16 numbers; hits: the filter allows half of the vectors or more: **A**. Gain over B 1.37-1.58x, C 1.47-4.7x, D 0.99-1.13x, E 0.99-1.16x, F 1.39-1.67x.
- size: about 20,000 vectors of 16 numbers; hits: the filter allows a tenth or less:
  - Compiled for plain x86-64: **C**. Gain over A 7.6-3792x, B 5.9-296x, D 2.7-7.9x, E 2.2-7.9x, F 0.85-0.98x. Slower than F in "0.1% allowed, time per query" (compiled for plain x86-64).
    - If the filter is only a test for one vector, so that number and list of the allowed ones are not known: **B** (`lucene-026`). Gain over A 1.29-27x.
      - If no more of the true results may be missed: **A**.
  - Compiled with AVX-512 allowed: **F** (`faiss-089` + `lucene-026`). Gain over A 11-4425x, B 7.6-269x, C 1.04-1.24x, D 3.1-8.8x, E 2.5-8.8x.
    - If the filter is only a test for one vector, so that number and list of the allowed ones are not known: **B** (`lucene-026`). Gain over A 1.39-28x.
      - If no more of the true results may be missed: **A**.
- size: about 20,000 vectors of 768 numbers; hits: the filter allows a tenth to a half: **B** (`lucene-026`). Gain over A 0.96-3.3x, C 3.2-14x, D 1.27-3.7x, E 1.05-3.9x, F 1.01-1.14x.
  - If no more of the true results may be missed: **A**. Gain over C 1.06-14x, D 1.10-1.38x, E 1.09-1.21x.
- size: about 20,000 vectors of 768 numbers; hits: the filter allows a fiftieth or less: **F** (`faiss-089` + `lucene-026`). Gain over A 70-74x, B 4.6-7.2x, C 1.29-1.39x, D 3.5x, E 3.3x.
  - If the filter is only a test for one vector, so that number and list of the allowed ones are not known: **B** (`lucene-026`). Gain over A 10-15x.
    - If no more of the true results may be missed: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `index-or-scan-for-a-small-part` if the vectors are split into fixed parts, and each part could have a graph of its own.
- Only 20,000 vectors were measured. A tenth of many millions is a long list: there take F, which compares the costs, or D or E, whose budget decides, and not C.
- B misses more of the true results when few vectors are allowed, most of all if they lie far from the question.
- In F count the cost in numbers read, not in distances: beside its distances the walk reads many links, the more the fewer vectors are allowed, and with short vectors these cost more than the distances. The fit used here for the walk is 400 x (length + 34 / allowed share); fit it to your own data.
- Not exactly the same result: within the share of the true results that is found; C is exact.
