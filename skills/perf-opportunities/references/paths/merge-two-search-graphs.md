# Merge two search graphs

Problem: Merge parts that each have a neighbour graph over their vectors into one graph.

Search words: hnsw, vector search

## Versions

- **A**: a new graph is built from nothing, one vector after the other
- **B** `lucene-023`: the graph of the largest part is kept, and the vectors of the others are inserted
- **C** `lucene-023` + `lucene-024`: a small covering set of the other parts is inserted first; each remaining vector starts at its neighbours in that set
- **D** `lucene-023` + `lucene-024`: the same, with a candidate list half as long for the remaining vectors

## Go straight to

- size: any: **D** (`lucene-023` + `lucene-024`). Gain over A 1.88-13x, B 1.54-1.74x, C 1.41-1.55x.

## Notes

- Measure the share of true neighbours after several merges in a row, not only after the first one: losses add up.
- The largest graph can be kept only if few of its vectors were deleted.
- Not exactly the same result: within another graph: the share of true neighbours that a search finds stays within about two percent.
