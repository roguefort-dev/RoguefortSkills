# Refine many starts

Problem: Refine several starts of a clustering (assign points, move centres, again) and keep the best result.

Search words: k-means, lloyd, prune

## Versions

- **A**: all 16 rounds for all starts
- **B** `jolt-016` + `libdeflate-013`: a start ends when a round changes nothing
- **C** `faiss-010`: a start ends when a round gains less than 1%. Not exact.
- **D** `astcenc-004`: a start is left when even 20% gain in each round to come would not beat the best one. Not exact.
- **E** `astcenc-004`: the same with 5%. Not if a result that is clearly worse than the best one will not do. Not exact.
- **F** `astcenc-004` + `jolt-016`: 5%, and the end when nothing changes. Not if a result that is clearly worse than the best one will not do. Not exact.
- **G** `box2d-074`: three rounds at most for each start. Not exact.
- **H** `opus-003`: three rounds for all, then only the best two go on. Not exact.

## Go straight to

- shape: any: **F** (`astcenc-004` + `jolt-016`). Gain over A 2.9-12x, B 1.18-2.6x, C 1.02-2.5x, D 2.9-5.4x, E 2.2-4.2x, G 0.68-1.93x, H 0.63-2.4x. Slower than G in "noise: ns per set" (compiled for plain x86-64), H in "noise: ns per set" (compiled for plain x86-64).
  - If a result that is clearly worse than the best one will not do: **G** (`box2d-074`). Gain over A 4.3-6.7x, B 1.00-2.1x, C 1.14-1.87x, D 2.0-4.4x, H 0.92-1.33x.
    - If the result must be exact: **B** (`jolt-016` + `libdeflate-013`). Gain over A 2.1-6.7x.

## Notes

- See the path `refine-many-divisions` if there are only a few rounds and each gains little.
- Not exactly the same result: within the error of the best result: A and B give the same, the others may miss it, E and F by the most.
