# Parents with a matching child

Problem: Child rows are stored directly before their parent; give the parents of a list of child rows, each once and in order.

Search words: block join, nested

## Versions

- **A**: the key of each child is looked up in a hash table of the parents, then the hits are sorted and repeats are dropped
- **B**: the row number of the parent stands beside each child; equal neighbours are dropped. Takes more memory.
- **C** `rocksdb-001`: a search by halves in the sorted row numbers of the parents
- **D** `lucene-112`: one bit for each row marks the parents; the next set bit behind the child is its parent

## Go straight to

- use: the time counts: **D** (`lucene-112`). Gain over A 3.0-11x, B 0.88-1.82x, C 4.7-24x. Slower than B in "2 children on average, 1 in 2 matches" (compiled for plain x86-64).
- use: the memory for the link counts (fewest bytes per child): **D** (`lucene-112`). Gain over B 21-30x, C 1.52-11x.

## Notes

- See the path `parents-of-children-in-any-order` if the children are stored in another table.
- The marks work only while each family stays together: a changed child means that the whole family is written again.
- The child rows of the list must be in rising order, or repeats do not stand side by side.
