# Take the smallest items

Problem: Take the smallest members out of a set that is ordered by a score, one or 100 for each request, and write their names into an answer.

Search words: sorted set, skip list, b-tree

## Versions

- **A**: the first member is copied, then removed by its key
- **B** `valkey-007`: the first member is cut off at the edge of the tree, without a search, and used before it is freed
- **C** `valkey-007`: all members that a request needs are taken from the first leaf as one run
- **D** `ffmpeg-005`: a binary heap instead of a tree. Not if the members have to be found in order later, or by their score.

## Go straight to

- size: any: **C** (`valkey-007`). Gain over A 1.30-4.8x, B 1.08-2.4x, D 1.60-9.0x.

## Notes

- See the path `queue-that-gives-the-smallest-first` if nothing but the smallest item is ever asked for.
- See the path `rank-in-an-ordered-set` if the set is asked for ranks and stays as it is.
- See the path `search-by-score-then-name` if the place of one known member is looked for.
- Only the lowest level of the tree was built, as a list of leaves; a full tree also has counts to update on the way up.
- A second index over the names, as many sets have it, loses its entry before the member is freed.
