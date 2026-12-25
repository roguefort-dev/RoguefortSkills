# Pairs checked after an insertion

Problem: A node keeps a short sorted list of neighbours in which no two may be too close to each other; after each insertion find the one that has to go.

Search words: distance, pruning, hnsw, vector search

## Versions

- **A**: all pairs of the list are tested again
- **B** `faiss-018`: each element has a mark "tested against all in front of it"; only pairs with a new one are tested
- **C** `faiss-018` + `faiss-027`: a table keeps the answer for each pair, filled when a pair is asked for. Takes more memory.
- **D** `faiss-018`: each element keeps the time of its last test; it is compared only with those in front of it that came later

## Go straight to

- hits: an insertion often finds a pair that is too close: **D** (`faiss-018`). Gain over A 2.1-19x, B 1.02-1.13x, C 1.30-1.60x.
- hits: no pair is ever too close: **B** (`faiss-018`). Gain over A 7.2-14x, C 1.37-2.9x, D 1.10-1.37x.
- use: a distance is costly, so their number counts (fewest per insertion): **D** (`faiss-018`). Gain over A 5.5-27x, B 1.00-1.76x, C 1.00x.
- Anything else: **B** (`faiss-018`), the best over all measured cases without special needs. Gain over A 2.1-18x.

## Notes

- The test may depend on the two elements only. If it depends on anything that changes, all marks must be cleared.
- With marks: a walk that stops at a pair has not compared the elements in front of it with the new ones, so they lose their marks. If the walk finds no pair, all marks stay.
