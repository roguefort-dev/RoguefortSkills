# Prefixes of a key

Problem: Find all stored prefixes with which a key begins, the shortest first.

Search words: trie, longest prefix, router, nested

## Versions

- **A**: the key is compared with each prefix, and the prefixes are sorted by length
- **B** `nginx-008`: a tree with one node for each letter, and a hash table from letter to child in each node
- **C** `nginx-008`: the same tree with the letters of all children in one array, searched one by one
- **D** `envoy-013` + `nginx-008`: the tree in one array, and a chain of nodes with one child is stored as one piece of text
- **E**: a lookup in one hash table for each length that occurs
- **F**: the prefixes are sorted, each with a link to the longest other prefix it begins with: one binary search, then along the links

## Go straight to

- hits: some keys begin with a stored prefix, others with a letter that no prefix begins with: **D** (`envoy-013` + `nginx-008`). Gain over A 1.65-3142x, B 1.76-4.8x, C 1.03-1.63x, E 1.34-17x, F 1.72-6.5x.
- hits: every key already begins with a letter that no prefix begins with: **B** (`nginx-008`). Gain over A 5.8-12575x, C 0.91-1.10x, D 1.01-1.27x, E 4.8-37x, F 5.2-20x.
- Anything else: **D** (`envoy-013` + `nginx-008`), the best over all measured cases without special needs. Gain over A 1.65-10742x.

## Notes

- See the path `names-that-begin-with-wanted-prefixes` if the names are sorted and the prefixes are searched in them.
- See the path `code-under-any-of-several-prefixes` if the prefixes are bits.
- See the path `value-of-the-longest-matching-prefix` if the prefixes are bits of an address and only the longest counts.
- The time to build the tree is not measured. The joined chains are the hardest to change, so they suit a list that seldom changes.
- Keys that share many letters with a prefix and then differ were not measured apart.
- The children of a node are searched one by one. If strangers choose the prefixes, a node can have up to 256.
- Where no key begins like a prefix, the two trees with one node for each letter took the same time within the difference between two runs, and the joined chains only a little more; a mixed load is better served by the chains.
