# Graph search that has converged

Problem: Find the k nearest vectors with an approximate walk through a graph.

Search words: nearest neighbor, hnsw, beam search

## Versions

- **A**: always from the same node, until no candidate can enter the list of the best
- **B** `lucene-052`: the walk stops at the third round in a row in which nearly nothing new came into the list. Not if only a few more of the true results may be missed. Not if no more of the true results may be missed.
- **C** `lucene-052`: the same at the eighth round. Not if no more of the true results may be missed.
- **D** `lucene-052`: the same at the 21st round. Not if no more of the true results may be missed.
- **E** `faiss-010`: the walk stops when the mean distance of the list hardly fell for 2 rounds in a row. Not if only a few more of the true results may be missed. Not if no more of the true results may be missed.
- **F** `faiss-010`: the same after 8 rounds in a row. Not if no more of the true results may be missed.
- **G** `lucene-028`: the walk starts from results of a search before, or of another method. Not if nothing is known that is probably near the goal.
- **H** `lucene-028` + `lucene-052`: start from such results and stop at the eighth quiet round. Not if nothing is known that is probably near the goal. Not if no more of the true results may be missed.

## Go straight to

- size: about 10 results wanted; use: the time counts: **E** (`faiss-010`). Gain over A 1.37-1.99x, B 1.08-1.21x, C 1.29-1.48x, D 1.35-1.86x, F 1.23-1.30x, G 1.01-1.83x, H 0.95-1.40x.
  - If only a few more of the true results may be missed: **H** (`lucene-028` + `lucene-052`). Gain over A 1.42-1.45x, C 1.04-1.35x, D 1.24-1.42x, F 0.92-1.33x, G 1.06-1.35x.
    - If nothing is known that is probably near the goal: **F** (`faiss-010`). Gain over A 1.07-1.54x, C 1.02-1.14x, D 1.07-1.43x.
      - If no more of the true results may be missed: **A**.
- size: about 100 results wanted; use: the time counts: **B** (`lucene-052`). Gain over A 2.5-2.6x, C 1.16-1.18x, D 1.34-1.35x, E 1.14-1.18x, F 1.49-1.54x, G 2.4x, H 1.05-1.06x.
  - If only a few more of the true results may be missed: **H** (`lucene-028` + `lucene-052`). Gain over A 2.4-2.5x, C 1.10-1.11x, D 1.28x, F 1.41-1.47x, G 2.3x.
    - If nothing is known that is probably near the goal: **C** (`lucene-052`). Gain over A 2.2x, D 1.15-1.16x, F 1.27-1.34x.
      - If no more of the true results may be missed: **A**.
- use: the share of true results counts (highest share): **A**. Gain over B 1.01-1.29x, C 1.00-1.17x, D 1.00-1.09x, E 1.04-1.17x, F 1.01-1.06x, G 0.99-1.00x, H 1.00-1.17x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- B and E miss the most. With 100 wanted results the versions that stop early miss clearly more of them. Measure the share with your own data.
- Measured with 30,000 short vectors. There wrong hints did no harm to the result and cost little time.
- Not exactly the same result: within the share of the true results that is found.
