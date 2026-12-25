# Batch of keys in a sorted list

Problem: Look up a batch of words in a sorted list of words.

Search words: galloping, dictionary

## Versions

- **A**: a search by halves over the whole list for each word
- **B** `rocksdb-002` + `croaring-003`: the words are sorted first; a cursor moves forward with doubled steps, then a search by halves in the last step. Not if the answers must come in the order of the questions.
- **C** `rocksdb-002` + `croaring-003`: the same cursor without the sort, for words that come sorted. Not if the words of a batch come in any order.
- **D**: the words are sorted first, then one walk over both lists. Not if the answers must come in the order of the questions.

## Go straight to

- size: about 100 words, far apart; order: sorted: **A**. Gain over B 1.21x, C 1.17-1.18x.
- size: about 100 words, near each other; order: sorted: **C** (`rocksdb-002` + `croaring-003`). Gain over A 1.68-1.69x, B 1.11-1.12x.
  - If the words of a batch come in any order: **B** (`rocksdb-002` + `croaring-003`). Gain over A 1.50-1.52x.
    - If the answers must come in the order of the questions: **A**.
- size: about 100 words; order: any order: **A**. Gain over B 1.24-1.25x.
- size: thousands of words or more; order: sorted: **C** (`rocksdb-002` + `croaring-003`). Gain over A 1.42-3.4x, B 1.04-1.33x, D 1.14-1.56x.
  - If the words of a batch come in any order: **B** (`rocksdb-002` + `croaring-003`). Gain over A 1.34-2.6x, D 0.86-1.50x. Slower than D in "batch of 100000, sorted, ns per key" (compiled with AVX-512).
    - If the answers must come in the order of the questions: **A**.
- size: thousands of words or more; order: any order: **B** (`rocksdb-002` + `croaring-003`). Gain over A 1.31-2.0x, D 0.94-1.35x.
  - If the answers must come in the order of the questions: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `keys-in-rising-order-through-a-tree` if the words are in a tree of characters.
- See the path `rising-keys-in-a-sorted-list` if the keys are numbers that come in rising order.
- The list held 200,000 words. A batch of 100 words touches so few of them that a sort does not pay.
