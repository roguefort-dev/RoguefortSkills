# Bitmaps of chosen versions

Problem: Make for some versions of a history a bitmap of all versions behind them.

Search words: reachability, ancestor, commit graph, depth-first

## Versions

- **A**: a full walk for each of the chosen versions
- **B** `box2d-001`: the oldest chosen version comes first; a walk with a stack that meets a version whose bitmap is finished takes over all its bits and does not go further there
- **C** `git-103`: each bitmap is stored with all its bits
- **D** `git-103` + `croaring-001`: pieces of 65,536 bits that are empty or full are stored as one mark
- **E** `box2d-001`: the same, but each walk takes the version with the highest level first

## Go straight to

- use: the bitmaps should be made fast; size: 300 bitmaps for 20,000 versions, or 40 for 400,000: **E** (`box2d-001`). Gain over A 10-43x, B 9.1-11x.
- size: 20,000 versions; use: room for the bitmaps (fewest KB): **C** (`git-103`). Gain over D 3.3x.
- size: 400,000 versions; use: room for the bitmaps (fewest KB): **D** (`git-103` + `croaring-001`). Gain over C 1.71x.

## Notes

- See the path `versions-ahead-and-behind` for what the bitmaps are good for.
- See the path `objects-behind-some-but-not-others` for a question that uses them.
- See the path `versions-behind-one-start` if the question is asked once, for one branch.
- Take the version with the highest level first here too. With a stack, to take over finished bitmaps gained nothing when only 40 were made.
