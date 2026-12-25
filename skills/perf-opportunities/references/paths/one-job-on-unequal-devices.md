# One job on unequal devices

Problem: Share one job between a fast and a slow worker so that it ends as early as possible.

Search words: heterogeneous, hybrid, load balance, big.little

## Versions

- **A**: the job is cut into 16 equal pieces, and each worker takes the next one when it is free
- **B** `cycles-086`: the same, but when nothing is left the slow worker stops at a safe point and hands over the rest of its piece. Not if a worker cannot stop in the middle of a piece.
- **C** `ffmpeg-222`: four times as many smaller pieces from a shared counter
- **D** `faiss-094`: each piece is a part of what is left, so the pieces shrink

## Go straight to

- rate: the slow worker is about 3 times slower: **A**. Gain over B 0.92-0.96x, C 0.93-1.20x, D 0.91-0.94x.
- rate: the slow worker is about 20 times slower: **B** (`cycles-086`). Gain over A 1.38-1.39x, C 1.06-1.38x, D 3.3-3.8x.
  - If a worker cannot stop in the middle of a piece: **C** (`ffmpeg-222`). Gain over A 1.00-1.31x, D 2.5-3.5x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `shares-for-each-round-on-unequal-devices` if the same devices share the work of every round.
- Small pieces pay only while fetching a piece costs next to nothing.
