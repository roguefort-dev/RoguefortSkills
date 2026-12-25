# Key locks of one thread

Problem: One thread owns the data; each piece of work has to be sure that no other one holds the keys that it uses.

Search words: conflict, lock table, transaction, fingerprint

## Versions

- **A**: a list of holders for each key, in a map; each piece of work enters and leaves
- **B**: two counters for each key in a map, for readers and writers
- **C** `dragonfly-082`: two counters in an array, chosen by some bits of the hash of the key
- **D** `dragonfly-020`: lists of holders, but work that runs to its end only tests its keys and never enters
- **E** `dragonfly-082` + `dragonfly-020`: the counters are only tested
- **F** `dragonfly-082` + `dragonfly-020`: the counters are only tested; the few pieces that pause while they hold keys enter theirs

## Go straight to

- use: pieces of work pause while they hold their keys: **C** (`dragonfly-082`). Gain over A 8.7-23x, B 3.4-9.7x.
- use: each piece of work runs to its end before the next one starts: **D** (`dragonfly-020`). Gain over A 37-189x, C 4.0-11x, E 3.4-14x, F 3.8-14x.
- Anything else: **C** (`dragonfly-082`), the best over all measured cases without special needs. Gain over A 8.7-23x.

## Notes

- Not exactly the same result: within needless waits: C, E and F may refuse a key because another key shares its counter.
