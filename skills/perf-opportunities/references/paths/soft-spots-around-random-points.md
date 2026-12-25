# Soft spots around random points

Problem: Add up soft spots of limited radius around random points, one point in each of the 27 cells around a place.

Search words: worley noise, metaballs, cellular noise

## Versions

- **A**: three hashes for a point; the weight of the spot (a hash and a sine) is worked out for every cell, then the distance is compared with the radius
- **B** `sqlite-032`: three hashes; the distance is compared first, the weight is worked out only inside the radius
- **C** `jemalloc-010`: one mixing step gives all three coordinates; the weight still comes first. Not if the pattern must stay as it is.
- **D** `jemalloc-010` + `sqlite-032`: one mixing step, and the distance is compared first. Not if the pattern must stay as it is.

## Go straight to

- size: any: **D** (`jemalloc-010` + `sqlite-032`). Gain over A 2.7-5.8x, B 1.44-2.1x, C 2.5-5.5x.
  - If the pattern must stay as it is: **B** (`sqlite-032`). Gain over A 1.84-3.0x.

## Notes

- See the path `cell-with-random-points` if only the nearest point is wanted.
- See the path `glow-of-spots-on-a-row` if the spots are given and lie on a row.
- The smaller the radius, the more the early compare saves.
- Not exactly the same result: within the pattern: C and D take other random points of the same quality.
