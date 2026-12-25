# Dictionary with shared endings

Problem: Store a sorted list of words in few bytes and answer whether a word is in it.

Search words: trie, dawg, prefix compression, front coding, automaton

## Versions

- **A**: a tree with a node for every beginning, nothing else shared
- **B** `re2-016`: built from the end; each finished node is looked up in a table of all nodes, and an equal one is used again. Not if each word has a value of its own in the tree.
- **C** `victoriametrics-039` + `re2-016`: the same with two tables of 4,096 nodes: hits move to the young one, and the old one is dropped when it is full. Not if each word has a value of its own in the tree.
- **D** `victoriametrics-039` + `re2-016`: the same with two tables of 256 nodes. Not if each word has a value of its own in the tree.
- **E** `re2-016`: one table of 8,192 nodes, emptied when it is full. Not if each word has a value of its own in the tree.
- **F** `envoy-013`: a tree in which a chain of single nodes is one piece of text
- **G** `rocksdb-059`: sorted words, each as the difference to the one before; every 16th is whole, for the search

## Go straight to

- use: bytes count; shape: words of a language (fewest bytes per word): **G** (`rocksdb-059`). Gain over A 3.6-4.0x, B 1.11-1.89x, C 1.35-1.89x, D 1.79-2.3x, E 1.42-1.89x, F 1.75-1.77x.
- use: bytes count; shape: many keys with the same few endings, such as numbers with a state (fewest bytes per word): **B** (`re2-016`). Gain over A 12x, C 1.14x, D 1.60x, E 1.20x, F 4.5x, G 2.8x.
  - If each word has a value of its own in the tree: **G** (`rocksdb-059`). Gain over A 4.4x, F 1.62x.
- use: speed of building counts: **G** (`rocksdb-059`). Gain over A 8.2-17x, B 12-36x, C 11-24x, D 12-26x, E 9.8-22x, F 3.7-4.9x.
- use: speed of searching counts; shape: words of a language: **A**. Gain over B 0.90-0.96x, C 0.91-0.95x, F 1.09-1.12x, G 2.0-2.2x.
- use: speed of searching counts; shape: many keys with the same few endings: **B** (`re2-016`). Gain over A 1.40-1.69x, C 1.00x, F 1.27-1.31x, G 2.1x.
  - If each word has a value of its own in the tree: **F** (`envoy-013`). Gain over A 1.11-1.29x, G 1.58-1.65x.
- Anything else: **G** (`rocksdb-059`), the best over all measured cases without special needs. Gain over A 0.45-17x. Slower than A in "200000 words, ns per search" (compiled with AVX-512).

## Notes

- See the path `number-inside-sorted-keys` if the keys hold numbers.
- See the path `saved-list-of-many-paths-loaded` if each path has a record of its own and all are loaded.
- See the path `texts-that-share-a-beginning` if the packed list is given and all its texts are unpacked.
- The table of all nodes (B) grows with the dictionary while it is built; C, D and E bound it and miss some equal endings.
- As measured, G holds words of up to 255 bytes, and A to F addresses of 3 bytes, so up to 16 MB: take wider fields for more.
