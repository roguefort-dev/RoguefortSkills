# One of many words at this place

Problem: Which word of a fixed list stands at this place of the text?

Search words: trie, longest match, keyword, tokenizer, dictionary

## Versions

- **A**: the words are compared one after the other
- **B** `re2-021`: a table by the first letter gives the few words that begin with it
- **C** `re2-021` + `envoy-013`: a tree of common beginnings at every depth, with its nodes in one array
- **D** `haproxy-009`: a few bits of the first two letters, chosen so that the lists stay short, give the words to compare
- **E** `haproxy-009`: for each length of a word a small table without collisions; the lengths are tried in turn, and the word is compared

## Go straight to

- size: up to some dozen words: **B** (`re2-021`). Gain over A 1.43-8.8x, C 0.87-2.1x, D 0.92-1.59x, E 1.12-2.7x. Slower than C in "40 words, other text, hardly any word" (compiled with AVX-512).
- size: hundreds of words; hits: a word stands at nearly every place: **E** (`haproxy-009`). Gain over A 9.7-10x, B 1.86-1.96x, C 1.61-1.62x, D 1.65-1.66x.
- size: hundreds of words; hits: often there is no word, or one that differs in a letter: **C** (`re2-021` + `envoy-013`). Gain over A 22-57x, B 2.7-5.3x, D 2.1-3.8x, E 0.96-1.64x.
- Anything else: **B** (`re2-021`), the best over all measured cases without special needs. Gain over A 1.43-12x.

## Notes

- No word of the list was the beginning of another. If one is, the versions can name different words: decide whether the first or the longest counts, and test for it.
- E loads eight bytes at a time, so the text needs at its end at least as many spare bytes as the longest word has. D needs words of at least two letters.
