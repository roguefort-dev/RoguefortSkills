# Rewrite a tree of expressions

Problem: Run a rule over a tree that changes few of its nodes, where each new node computes facts about its children again.

Search words: clone, visitor, optimizer

## Versions

- **A**: every node is built anew
- **B** `kafka-059`: the children are rewritten into a new list; if all are the same objects as before, the old node is returned, and its facts are kept if those of the children are the same
- **C** `pebble-003` + `kafka-059`: a call returns nothing if nothing changed below; only the nodes on the path to a change are copied
- **D** `datafusion-106`: the tree is changed in place: each child stays in its slot, and facts are computed again only above a leaf whose facts changed. Not if others still hold the old tree.
- **E** `redis-038`: the tree is searched for a node to change first; only if there is one, every node is built anew
- **F** `redis-038` + `kafka-059`: the same search first, then as B

## Go straight to

- hits: the rule changes nothing: **E** (`redis-038`). Gain over A 33-55x, B 5.9-7.9x, C 1.47-1.64x, D 1.39-1.62x, F 0.99-1.04x. Take it only if that is nearly always so, because with one change E costs as much as A; F costs the same here and far less then.
- hits: one leaf to a tenth of the leaves change: **D** (`datafusion-106`). Gain over A 3.7-35x, B 1.50-7.3x, C 1.03-4.3x, E 3.3-34x, F 1.65-7.4x.
  - If others still hold the old tree: **C** (`pebble-003` + `kafka-059`). Gain over A 2.8-21x, B 1.15-3.9x, E 2.5-22x, F 1.22-4.0x.
- Anything else: **C** (`pebble-003` + `kafka-059`), the best over all measured cases without special needs. Gain over A 2.8-33x.

## Notes

- D is still correct for a shared tree, but it copies every node that has a second owner.
- D loses the old tree. If a rule can fail halfway, or must be undone, keep the old one with C.
- Trees with reference counts were measured, of 100 and 10,000 nodes.
