# Cells of a tree with loose bounds

Problem: Build a tree over points in several dimensions, whose cells have bounds, and ask it for all points in a box.

Search words: range query, kd-tree

## Versions

- **A**: each cell takes the bounds of its parent, cut at the split
- **B** `lucene-010`: the same, but on every fourth level the bounds are worked out from the points
- **C**: the bounds are worked out from the points on every level
- **D** `box2d-001`: cut bounds while building; at the end each leaf gets the bounds of its points
- **E** `lucene-010` + `box2d-001`: every fourth level and the leaves

## Go straight to

- use: queries; shape: points spread evenly: **A**. Gain over B 0.99-1.02x, C 0.99-1.07x, D 0.97-1.03x, E 0.99-1.02x.
- use: queries; shape: points near a line or in clusters: **B** (`lucene-010`). Gain over A 1.09-1.36x, C 0.97-1.03x, D 0.97-1.06x, E 0.98-1.02x.
- use: building: **A**. Gain over B 1.01-1.24x, C 1.12-2.2x, D 1.00-1.14x, E 1.04-1.36x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The order of the points inside the answer may differ.
- Work out the bounds with a compare that does not lose NaN, or keep such points out of the tree.
- Not exactly the same result: within the shape of the tree: the cells may be cut elsewhere, the answers to queries are the same.
