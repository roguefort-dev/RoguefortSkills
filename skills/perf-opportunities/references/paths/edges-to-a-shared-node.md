# Edges to a shared node

Problem: Keep for each node which parents point to it, and answer how many edges come in and whether there is more than one parent.

Search words: small vector, back-reference, predecessor

## Versions

- **A**: a list with an entry for each edge
- **B** `harfbuzz-131`: a small hash map from parent to number of edges, and two counters: edges and parents
- **C** `harfbuzz-131`: a list of parents with the number of edges of each, searched from the front

## Go straight to

- size: up to about 8 edges for a node: **A**. Gain over B 1.27-5.3x, C 1.32-5.9x.
- size: about 1,000 edges for a node; use: edges are only added: **A**. Gain over B 1.82-3.1x, C 4.4-67x.
- size: about 1,000 edges for a node; use: edges are also removed, or questions asked: **B** (`harfbuzz-131`). Gain over A 1.95-9.1x, C 2.7-24x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- No version keeps the order of the edges when one is removed: A as measured moves the last entry into the gap. If the order counts, take A and move up all later entries.
- The map of B stores the number of the parent plus one, so that 0 means "empty": the largest number cannot be a parent.
- If the parents come in random order, the search of C ends at a place that the processor often guesses wrong, even with three parents. If they come in turn, C is about as fast as B or faster.
