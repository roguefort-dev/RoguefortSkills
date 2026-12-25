# Parents of children in any order

Problem: Child rows lie in another table than their parents, in any order; give the parents of a list of child rows, each once and in order.

Search words: set bits, hash table, join

## Versions

- **A**: the key of each child is looked up in a hash table of the parents, then the hits are sorted and repeats are dropped
- **B**: the row number of the parent stands beside each child; each parent sets its bit, then all set bits are read in order. Takes more memory.

## Go straight to

- hits: 1 child in 100 or more matches: **B**. Gain over A 3.6-29x.
  - If memory is tight: **A**.
- hits: 1 child in 10,000 matches; size: about 2 children for each parent: **A**. Gain over B 1.71-1.85x.
- hits: 1 child in 10,000 matches; size: about 20 children for each parent: **B**. Gain over A 1.84-1.92x.
  - If memory is tight: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `parents-with-a-matching-child` if children can be stored directly before their parent.
- The walk over the bits costs the same for few hits as for many. For a handful of hits it should be better to sort the row numbers; that was not measured.
