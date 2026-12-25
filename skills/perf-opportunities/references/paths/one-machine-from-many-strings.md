# One machine from many strings

Problem: Build one state machine that finds many plain strings in one pass over a text.

Search words: aho-corasick, automaton, trie, failure link, multi-pattern

## Versions

- **A**: a machine for each string; the product of two machines is made, one string after the other
- **B**: the same products, but pairs first, then pairs of pairs
- **C**: the general way: a state is a set of places in the strings, and new sets are looked up in a hash table
- **D** `vectorscan-040`: a tree of common beginnings; one pass over it, level by level, adds the links back

## Go straight to

- size: any: **D** (`vectorscan-040`). Gain over A 3.2-226x, B 3.3-24x, C 6.2-187x.

## Notes

- See the path `many-strings-in-a-text` if the time to search the text counts.
- See the path `long-chains-of-states` if the machine exists, and it is too large or too slow to run.
- D works only for plain strings. A to C also hold for patterns.
- The states of D can have other numbers than those of A to C, and strings that end at the same place can be named in another order. The count of the states and the hits are the same.
- Measured with strings of six different letters and eight places in the row of each state.
