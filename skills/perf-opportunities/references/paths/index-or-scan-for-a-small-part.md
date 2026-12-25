# Index or scan for a small part

Problem: Find the nearest vectors to a query in a part of a collection, when the parts have very different sizes.

Search words: brute force, ivf, knn

## Versions

- **A**: a search graph is built for every part. Not exact.
- **B**: no graph; every query scans all vectors of the part
- **C** `lucene-053`: a graph only for parts that hold more vectors than a search in the graph is expected to visit. Not exact.
- **D** `faiss-089`: a graph only when the number of vectors times their length passes a limit. Not exact.

## Go straight to

- size: up to about 200 vectors; use: many queries: **B**. Gain over A 2.9-3.5x, C 0.99-1.00x, D 0.98-1.00x.
- size: 1,000 to 3,000 vectors; use: many queries: **B**. Gain over A 1.05-2.1x, C 1.07-2.1x, D 0.98-1.00x.
- size: 10,000 vectors; use: many queries: **A**. Gain over B 2.3-2.5x, C 1.01x, D 0.99-1.00x.
  - If the result must be exact: **B**.
- use: the part is filled and rarely asked: **B**. Gain over A 69-4701x, C 1.33-4686x, D 0.88-4714x. Slower than D in "part of 200, time to fill" (compiled for plain x86-64).
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.40-4701x. Slower than A in "part of 10000, time per query" (compiled for plain x86-64).

## Notes

- See the path `graph-search-with-a-filter` if there is one graph of all vectors, and the filter comes with the query.
- Measured with 16 numbers for each vector and 10 results wanted. Longer vectors, more results and slower memory move the limit, so measure it for your own data.
- The limit of C counts visited vectors. A step of a scan is much cheaper than a visit in the graph, so the scan still wins somewhat above it.
- Not exactly the same result: within the misses of the search graph: a scan finds all true neighbours, the graph misses a few.
