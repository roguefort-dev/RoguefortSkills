# Keys that match a pattern

Problem: Find all keys of a sorted list that match a pattern given as a table of states.

Search words: automaton, dfa, regex, trie

## Versions

- **A**: every key is run through the states from its first byte
- **B** `tantivy-041`: the states are kept for each byte of the last key; a key goes on where it differs from the key before
- **C** `tantivy-016`: the keys lie in blocks of 64; a block is left out if no text between the last key of the block before and its own last key can match
- **D** `lucene-018`: when a key fails, the smallest text that could still match is computed, and a binary search jumps to it
- **E** `re2-002`: as soon as a state is reached from which everything matches, the rest of the key is not read
- **F** `lucene-018` + `re2-002`: jumps as in D; if everything with a beginning matches, a search finds the end of that range and the range is taken as a whole

## Go straight to

- shape: the pattern begins with letters and ends with "anything": **F** (`lucene-018` + `re2-002`). Gain over A 2.8-131x, B 3.1-150x, C 1.41-55x, D 0.89-20x, E 3.4-172x. Slower than D in "2000 keys, s[aeo]n.*, 11 match, ns per key" (compiled with AVX-512).
- shape: the pattern begins with letters or a small choice, and needs more letters behind them: **D** (`lucene-018`). Gain over A 1.99-152x, B 2.2-182x, C 1.58-130x, E 2.3-206x, F 1.00-1.17x.
- shape: the pattern begins with "anything" and needs some letters: **B** (`tantivy-041`). Gain over A 1.05-1.13x, C 1.08-1.25x, D 1.20-1.32x, E 1.36-1.88x, F 1.44-1.95x.
- shape: every key matches: **E** (`re2-002`). Gain over A 6.7-24x, B 5.9-22x, C 6.9-26x, D 7.8-26x, F 1.00x.
- Anything else: **F** (`lucene-018` + `re2-002`), the best over all measured cases without special needs. Gain over A 0.57-149x. Slower than A in "2000 keys, part .*nes.*, 159 match, ns per key" (compiled for plain x86-64).

## Notes

- See the path `machine-that-fell-behind` if the machine has to catch up over a stretch of text.
- The states from which nothing can match any more, and those from which everything matches, must be known.
- The first bytes of every matching key are read in all versions. If only the number of matches or their first and last place is needed, E and F do not touch the keys of a range at all, and their gain is far larger.
- B needs the number of equal first bytes stored with each key.
