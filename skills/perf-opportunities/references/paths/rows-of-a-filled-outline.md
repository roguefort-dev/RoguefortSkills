# Rows of a filled outline

Problem: Fill an outline of straight edges row by row: find for every row the spans that lie inside.

Search words: scanline, polygon fill, edge list, rasterizer, active edge

## Versions

- **A**: for each row all edges are tested, and the crossings are sorted
- **B** `kafka-011` + `melonds-169`: the edges are sorted by their first row; a list of those that cross the row is kept in order, and each one adds its slope from row to row
- **C** `kafka-011` + `melonds-169` + `entt-002`: the same, but a finished edge is overwritten by the last one of the list
- **D**: for each edge all its crossings are written to the lists of their rows; then each list is sorted
- **E** `redis-006` + `kafka-011` + `melonds-169`: as D if there are at least as many edges as rows, else as B
- **F** `skia-001` + `melonds-169`: one chain of left edges and one of right edges; each row takes one of both. Not if the outline may have dents or cross itself.

## Go straight to

- shape: convex: **F** (`skia-001` + `melonds-169`). Gain over A 2.3-42x, B 2.4-5.5x, C 2.6-5.5x, D 1.80-4.1x, E 2.4-5.4x.
  - If the outline may have dents or cross itself: **D**. Gain over A 1.25-10x, B 0.92-1.81x, C 0.95-1.91x, E 0.91-1.81x.
- shape: not convex: **D**. Gain over A 1.17-4.2x, B 1.03-2.7x, C 1.15-4.1x, E 1.00-1.48x.
- shape: not convex, few edges that each cross many rows: **B** (`kafka-011` + `melonds-169`). Gain over A 1.68-1.82x, C 1.06-1.11x, D 1.44-1.52x, E 1.00-1.01x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 1.17-10x.

## Notes

- See the path `upright-edges-of-a-clip` if all edges stand upright, and a mask is wanted.
- The places are kept in fixed point. With floats, adding the slope row by row gathers rounding errors, and B to F can differ from A.
- Test again after a turn or a cut whether the outline is still convex.
- B to F need the edges cut to the rows of the picture first. Else B and C never take in an edge that begins above the first row, nor any edge after it, D writes outside its lists, and F hands out rows outside the picture. A copes with such edges.
