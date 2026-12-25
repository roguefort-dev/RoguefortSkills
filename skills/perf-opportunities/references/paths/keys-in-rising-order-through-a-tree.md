# Keys in rising order through a tree

Problem: Look up a batch of words in a tree with one node for each character.

Search words: trie, automaton, spell check

## Versions

- **A**: every word starts at the root
- **B** `tantivy-041`: the nodes along the last word are kept; the next word goes on behind the part that both share
- **C** `tantivy-041`: the words are sorted first, then the same. Not if the answers must come in the order of the questions.

## Go straight to

- order: the words come sorted: **B** (`tantivy-041`). Gain over A 1.11-1.71x, C 1.06-1.36x.
- order: the words come in any order: **A**. Gain over B 0.93-1.09x, C 1.05-1.21x.
- Anything else: **B** (`tantivy-041`), the best over all measured cases without special needs. Gain over A 0.92-1.71x.

## Notes

- See the path `batch-of-keys-in-a-sorted-list` if the words are in a sorted list and not in a tree.
- B must also shorten the kept path when a word is not found.
- The path of B and C needs room for the longest word.
