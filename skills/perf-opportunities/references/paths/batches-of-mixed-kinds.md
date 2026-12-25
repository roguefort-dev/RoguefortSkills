# Batches of mixed kinds

Problem: Run queries of several kinds in batches of 8; a batch of one kind can use vector code, a mixed one cannot.

Search words: counting sort, group by

## Versions

- **A**: batches in the order of arrival; a mixed batch falls back to one query at a time
- **B**: every query alone, with a branch on its kind
- **C** `embree-081`: a small bucket for each kind, run as soon as it holds a full batch
- **D** `ispc-043`: inside each batch one round for each kind that occurs
- **E** `duckdb-021`: a counting sort of all queries by kind, then batches of one kind

## Go straight to

- order: kinds at random: **E** (`duckdb-021`). Gain over A 1.04-2.6x, B 1.05-2.4x, C 0.95-1.35x, D 1.10-3.4x.
- order: runs of about 20 or more of one kind, or nearly all of one kind: **A**. Gain over B 1.33-2.3x, C 1.13-2.2x, D 0.97-1.24x, E 1.24-1.56x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `lanes-that-choose-different-tables` if each lane of a vector reads from a table that it chooses itself.
- A bucket (C) holds a query back until it is full, and the sort (E) needs all queries first.
