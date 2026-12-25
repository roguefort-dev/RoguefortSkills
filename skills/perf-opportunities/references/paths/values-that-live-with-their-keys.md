# Values that live with their keys

Problem: Mark what is alive when the value of a pair lives only if its key lives, as in a table with weak keys.

Search words: ephemeron, weak map, garbage collector, fixpoint, worklist

## Versions

- **A**: all pairs of all tables are looked at again and again until nothing changes
- **B** `faiss-020`: only pairs whose key was not alive in the last round are looked at again; two lists take turns
- **C** `faiss-020`: the same with one list that is made shorter in place
- **D** `ffmpeg-022`: a pair whose key is not alive yet is hung up at that key; when the key is marked, its pairs are done
- **E** `faiss-020` + `ffmpeg-022`: four rounds with the short list, then the remaining pairs are hung up at their keys

## Go straight to

- shape: a value hardly ever leads to the key of another pair, or up to 4 times in a row among 100,000 pairs: **C** (`faiss-020`). Gain over A 1.18-1.80x, B 0.99-1.17x, D 0.95-1.30x, E 1.00-1.26x.
- shape: values lead to keys of other pairs, 50 times in a row or more, or 4 times among 1,000 pairs: **D** (`ffmpeg-022`). Gain over A 1.47-34x, B 1.72-29x, C 1.40-22x, E 1.28-1.91x.
- Anything else: **D** (`ffmpeg-022`), the best over all measured cases without special needs. Gain over A 1.07-34x.

## Notes

- To hang pairs up at a key takes a number for each object and room for the pairs that wait.
- The start needs up to one round more than there are steps in the longest chain.
- What is alive from the roots was marked before. That is not in the times.
