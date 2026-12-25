# Next item that counts

Problem: For each item of a row that counts, find the next one that counts.

Search words: trailing zeros, find next, sparse

## Versions

- **A**: every item walks forward to the next one that counts
- **B**: only items that count walk forward
- **C** `haproxy-003`: the walk goes on where the last one ended
- **D**: the last item that counted is kept; when the next one comes, the pair is complete
- **E** `dolphin-173`: a bit for each item; the lowest set bit behind the place is the answer

## Go straight to

- rate: nearly every item counts: **A**. Gain over B 1.45-1.84x, C 1.10-1.24x, D 0.89-0.99x, E 1.14-1.57x. Slower than D in "ahead, 40 items, 1 in 50 does not count, ns per item" (compiled for plain x86-64).
- rate: half of the items or fewer count: **E** (`dolphin-173`). Gain over A 3.6-562x, B 0.79-7.4x, C 0.70-6.5x, D 0.79-6.4x. Slower than B in "ahead, 40 items, all but 1 in 500, ns per item" (compiled for plain x86-64), C in "ahead, 2000 items, all but 1 in 500, ns per item" (compiled for plain x86-64), D in "ahead, 40 items, all but 1 in 500, ns per item" (compiled for plain x86-64).
- Anything else: **E** (`dolphin-173`), the best over all measured cases without special needs. Gain over A 0.64-562x. Slower than A in "ahead, 40 items, 1 in 50 does not count, ns per item" (compiled with AVX-512).

## Notes

- See the path `nearest-item-of-a-kind` if the search goes back.
- Mind the last item that counts: it has no next one.
