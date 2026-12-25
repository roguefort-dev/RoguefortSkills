# Join the closest items

Problem: Reduce a set of weighted points to a few by joining close pairs.

Search words: clustering, centroid, sketch

## Versions

- **A**: all pairs are looked at before each join of the closest pair
- **B** `libvips-008`: one look at all pairs, then the ten closest are joined. Not exact.
- **C** `brotli-013`: batches of 64 neighbours are reduced first, then what is left. Not exact.
- **D**: the nearest other item of each one is kept; after a join only those that pointed to one of the two look again

## Go straight to

- size: up to about 800 items: **C** (`brotli-013`). Gain over A 13-44x, B 1.59-4.5x, D 1.89-2.5x.
  - If the result must be exact: **D**. Gain over A 5.3-21x.
- size: about 2,000 items: **D**. Gain over A 54-61x, B 5.2-5.6x, C 0.91-0.99x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 5.3-61x.

## Notes

- See the path `histograms-joined-while-it-pays` if a join is judged by the cost of a code and not by a distance.
- Not exactly the same result: within the error: B joins in another order with about the same error, C has a larger error, D joins as A does, except among pairs at the same distance.
