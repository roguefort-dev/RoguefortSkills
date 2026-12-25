# Centres far from each other

Problem: Pick k items one by one, each time the one furthest from all items picked so far.

Search words: farthest point, k-center, sampling, distance

## Versions

- **A**: for every pick the distance of each item to all picked ones is worked out again
- **B** `faiss-013`: the smallest distance of each item is kept; a pick needs only the distances to the newest one
- **C** `faiss-013`: the same, and items equal to a picked one (distance 0) are left out
- **D** `faiss-013` + `faiss-008`: the same kept distance; the sum over the dimensions stops when it is above it
- **E** `faiss-013` + `x264-001`: the picked one nearest to each item is kept too; if the newest one is at least twice as far from that as the item is, the distance is not worked out
- **F** `faiss-013` + `faiss-019`: a hash table joins equal items first, then the kept distance on one of each
- **G** `faiss-013` + `astcenc-057`: one array for each dimension, the distances of 16 items at a time, the kept distance in vectors. Needs AVX2.

## Go straight to

- size: 64 picks or more; shape: hardly any items equal: **G** (`faiss-013` + `astcenc-057`). Gain over A 40-144x, B 3.2-5.0x, C 1.54-2.5x, D 1.70-2.9x, E 3.1-4.6x, F 3.8-5.1x.
  - On a processor without AVX2: **C** (`faiss-013`). Gain over A 24-55x, B 2.0-2.4x, D 0.92-1.10x, E 1.41-2.2x, F 2.0-2.8x.
- size: 64 picks or more; shape: nine of ten items equal to another: **F** (`faiss-013` + `faiss-019`). Gain over A 202-310x, B 7.9-8.9x, C 3.2-4.8x, D 3.4-5.2x, E 7.1-8.9x, G 2.0-2.1x.
- size: about 6 picks: **G** (`faiss-013` + `astcenc-057`). Gain over A 1.89-2.4x, B 1.14-1.64x, C 1.41-1.50x, D 1.70-1.83x, E 1.98-2.1x, F 3.5-5.1x.
  - On a processor without AVX2: **C** (`faiss-013`). Gain over A 1.69x, B 1.16x, D 1.30x, E 1.46x, F 3.6x.
- Anything else: **C** (`faiss-013`), the best over all measured cases without special needs. Gain over A 1.26-64x.

## Notes

- See the path `points-that-keep-a-distance` if every point is kept that is not too near a kept one.
- G compares as in the original only if the last block of 16 is filled up with copies of a picked item: zeros there could win.
- E holds only for a distance for which no detour is shorter than the direct way, such as the Euclidean one. With squared distances "twice as far" is a factor of four.
- G was measured with small whole numbers: the differences must fit 16 bits, and their squares added in pairs 32 bits.
- Not exactly the same result: within rounding: with whole numbers all pick the same items; with real numbers E and G may pick another one that is as far but for the last digits.
