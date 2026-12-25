# Results remembered for several arguments

Problem: Remember the results of a function with several arguments, and find the result again when the same arguments come.

Search words: cache key, hash table, tuple

## Versions

- **A**: the arguments become a list of shared nodes, each found or made through a hash table; the last node is the key of a second table
- **B** `duckstation-244`: one hash of all arguments; they are compared in place with those of the entry, and copied only when an entry is added
- **C** `kafka-087`: the same, and the hash is kept in the entry and compared first

## Go straight to

- size: 1 to 3 arguments: **C** (`kafka-087`). Gain over A 2.1-3.5x, B 0.98-1.20x.
- size: 8 to 32 arguments: **C** (`kafka-087`). Gain over A 2.7-5.7x, B 0.99-1.47x.
- use: memory (fewest bytes): **B** (`duckstation-244`). Gain over A 1.34-3.7x, C 1.02-1.11x.
- Anything else: **C** (`kafka-087`), the best over all measured cases without special needs. Gain over A 2.1-5.7x.

## Notes

- See the path `hash-of-a-nested-value` if an argument is made of nested parts.
- Arguments are compared by their numbers here: objects need a number that is never used again while an entry names it.
- The tables grow for ever: limit them, and use a hash that cannot be steered if the arguments come from strangers.
- C is ahead of B mostly where many results are new, because the table can grow without making the hashes again. If nearly all results are found, both are alike.
