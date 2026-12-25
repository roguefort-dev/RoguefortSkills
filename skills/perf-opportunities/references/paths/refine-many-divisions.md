# Refine many divisions

Problem: Refine 8 ways to divide the points of a small block, in at most 4 rounds that gain little each, and keep the best.

Search words: k-means, bc7, refinement, texture compression

## Versions

- **A**: all rounds for all divisions
- **B** `jolt-016` + `libdeflate-013`: a division ends when a round changes nothing
- **C** `astcenc-004`: a division is left when even 20% gain in each round to come would not beat the best one. Not exact.
- **D** `astcenc-004`: the same with 5%. Not if a result that is clearly worse than the best one will not do. Not exact.
- **E** `astcenc-004`: the same with 5%, the division with the best first error goes first. Not if a result that is clearly worse than the best one will not do. Not exact.
- **F** `astcenc-004`: 20%, best first. Not exact.
- **G** `astcenc-004`: 60%, best first. Not exact.
- **H** `opus-003`: one round for all, then only the best 2 go on. Not exact.
- **I** `opus-003`: one round for all, then only the best 3 go on. Not exact.
- **J** `opus-003`: one round for all, then only the best 4 go on. Not exact.

## Go straight to

- shape: any: **E** (`astcenc-004`). Gain over A 3.4-4.0x, B 1.99-2.8x, C 1.11-2.0x, D 0.99-1.08x, F 0.99-1.79x, G 1.02-2.8x, H 1.16-1.23x, I 1.32-1.49x, J 1.46-1.75x.
  - If a result that is clearly worse than the best one will not do: **F** (`astcenc-004`). Gain over A 1.91-3.9x, B 1.58-2.6x, C 1.09-1.17x, G 1.03-1.56x, H 0.69-1.22x, I 0.83-1.43x, J 0.97-1.66x. Slower than H in "ends of lines, noise: ns per set" (compiled for plain x86-64), I in "ends of lines, noise: ns per set" (compiled for plain x86-64).
    - If the result must be exact: **B** (`jolt-016` + `libdeflate-013`). Gain over A 1.20-1.81x.

## Notes

- See the path `refine-many-starts` if there are many rounds.
- See the path `pattern-with-the-best-fit` if there are hundreds of ways, and most of them should not be tried at all.
- Measure the largest gain that a round brings on your own data and use that as the limit: it decides how much is lost.
- Not exactly the same result: within the error of the best result: A and B give the same, the others may miss it, D and E by the most.
