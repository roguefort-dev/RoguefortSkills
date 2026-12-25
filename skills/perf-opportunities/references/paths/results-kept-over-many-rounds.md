# Results kept over many rounds

Problem: A cache of results with small buckets serves one round of work after the other; many keys come again in the next round.

Search words: lru, transposition table, aging, eviction

## Versions

- **A**: cleared before each round; in a full bucket the entry with the lowest worth leaves
- **B**: never cleared, the entry with the lowest worth leaves
- **C** `stockfish-038`: each entry holds the number of its round; worth less a malus for each round of age decides
- **D** `victoriametrics-039`: two caches of half the size; hits in the old one are copied, and they change places after some rounds
- **E** `dragonfly-032`: the place in the bucket is the age; a hit moves an entry one place forward
- **F** `rocksdb-093`: a small counter in each slot, raised by hits and lowered by the search for a victim

## Go straight to

- hits: nine keys of ten or more come again in the next round; use: speed counts: **E** (`dragonfly-032`). Gain over A 1.67-3.9x, B 0.98-2.5x, C 0.91-1.40x, D 1.11-1.49x, F 0.94-1.57x.
- hits: no key comes again; use: speed counts: **A**. Gain over B 1.25-1.26x, C 1.02x, D 1.01-1.03x, E 0.96-0.99x, F 1.01-1.02x.
- use: a miss is very dear, so the misses count (fewest misses): **C** (`stockfish-038`). Gain over A 1.00-94x, B 1.00-4.1x, D 1.04-10x, E 1.00-1.26x, F 1.00-1.11x.
- Anything else: **E** (`dragonfly-032`), the best over all measured cases without special needs. Gain over A 1.01-3.9x.

## Notes

- See the path `cache-eviction-policy` if there are no rounds.
- See the path `entries-not-used-for-a-while` if entries leave after a time and not for lack of room.
- Not exactly the same result: within which entries stay: an answer is always right.
