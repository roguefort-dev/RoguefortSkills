# Queries through many stages

Problem: Send a batch of yes-or-no queries through many stages; a query is done as soon as one stage says yes.

Search words: occlusion, ray, packet

## Versions

- **A**: every query goes through every stage
- **B**: the answer so far is looked at before each test
- **C** `embree-046`: batches of eight with a mask of the open queries; a batch ends when the mask is empty
- **D** `box2d-053`: a list of the open queries; answered ones are taken out after each stage
- **E**: one query after the other through all stages, stop at yes

## Go straight to

- hits: each stage answers about 1% of the open queries: **A**. Gain over B 1.01-1.33x, C 0.98-1.40x, D 1.06-1.68x, E 0.90-1.21x.
- hits: each stage answers 10% or more of the open queries: **E**. Gain over A 1.75-24x, B 1.17-4.0x, C 1.08-1.80x, D 0.92-1.36x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.82-24x. Slower than A in "1% answered by each stage, 1 comparisons" (compiled for plain x86-64).

## Notes

- See the path `several-yes-no-stages` if each stage searches a list and only yes or no is asked.
