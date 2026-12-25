# Cheapest words under a prefix

Problem: Find the k cheapest words that begin with a prefix.

Search words: autocomplete, top-k, trie

## Versions

- **A**: all words with the prefix are collected and sorted by cost
- **B** `sqlite-008`: a heap of the k best, the worst on top
- **C** `tantivy-010`: a buffer of 2k; when it is full it is cut at the median, and the k-th cost becomes the limit
- **D** `lucene-047`: a queue of open nodes ordered by the lowest cost below them; the cheapest one is opened next. Not if the words cannot lie in a prefix tree with the lowest cost below each node.
- **E** `lucene-047`: the same, but the way down to the cheapest word is followed at once, and only its neighbours go into the queue. Not if the words cannot lie in a prefix tree with the lowest cost below each node.

## Go straight to

- size: thousands of words below the prefix; use: best 5: **E** (`lucene-047`). Gain over A 73-230x, B 8.4-27x, C 3.9-12x, D 1.93-2.3x.
  - If the words cannot lie in a prefix tree with the lowest cost below each node: **C** (`tantivy-010`). Gain over A 17-20x, B 2.1-2.3x.
- size: up to a few hundred words below the prefix; use: best 5: **E** (`lucene-047`). Gain over A 1.63-7.5x, B 1.19-1.61x, C 0.82-1.49x, D 1.71-2.3x. Slower than C in "prefix of 3, 504 words below, best 5, ns per query" (compiled with AVX-512).
  - If the words cannot lie in a prefix tree with the lowest cost below each node: **C** (`tantivy-010`). Gain over A 1.12-7.9x, B 1.07-1.44x.
- size: thousands of words below the prefix; use: best 50, or a filter that lets one word in 10 pass: **C** (`tantivy-010`). Gain over A 2.8-11x, B 1.59-1.86x, D 3.7-5.9x, E 1.81-2.9x.
- size: thousands of words below the prefix; use: a filter that lets hardly any word pass: **A**. Gain over B 1.02-1.03x, C 1.00-1.05x, D 110-116x, E 26-36x.
- Anything else: **C** (`tantivy-010`), the best over all measured cases without special needs. Gain over A 0.96-20x.

## Notes

- When the cost of a word changes, the lowest costs up to the root change with it: the tree is for words that are rarely changed.
- The filter was a cheap test here. If it costs much, D and E ask it for fewer words.
- Words with equal cost need a second key (here the place in the sorted list), also in the tree; else the versions return different ones.
