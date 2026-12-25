# New keys in a full cache

Problem: A full cache gets a new key: does it go in, and which entry leaves for it?

Search words: tinylfu, admission, lru, frequency, scan resistance

## Versions

- **A**: every new key goes in, the entry not used for the longest time leaves
- **B** `nginx-074`: a key goes in only at its second request; a bitmap remembers the first
- **C** `rocksdb-096`: the first request leaves only the key in a list, the second one brings the entry in
- **D** `rocksdb-095`: two lists; a second hit moves an entry into the safe one, which has half of the room
- **E** `rocksdb-095`: the same, the safe list has 80% of the room
- **F** `memcached-056`: a hot, a warm and a cold list; a hit only sets a flag
- **G** `redis-004`: a small use count in each entry; the least used of a few random ones leaves
- **H** `caffeine-024`: a new key goes in only if small counters say that it is asked for more often than the entry it would push out
- **I** `caffeine-024` + `caffeine-025`: the same, but new keys stay in a small window first
- **J** `caffeine-024` + `caffeine-025` + `rocksdb-095`: window, counters, and two lists behind them
- **K** `caffeine-024` + `caffeine-025` + `rocksdb-095` + `caffeine-003`: the same, and now and then a key goes in against the counters

## Go straight to

- order: some keys stay popular, with or without scans in between; use: hits count (highest share): **E** (`rocksdb-095`). Gain over A 1.01-1.74x, B 1.02-1.26x, C 1.01-1.08x, D 1.00-1.11x, F 1.00-1.16x, G 1.02-1.64x, H 0.99-1.22x, I 0.99-1.22x, J 0.98-1.01x, K 0.98-1.01x.
- order: a loop over slightly more keys than fit; use: hits count (highest share): **H** (`caffeine-024`). Gain over B 523-6622x, G 1.03-1.09x, I 1.01x, J 1.01x, K 1.07-1.16x.
- order: new keys are asked for a few times shortly after each other and never again; use: hits count (highest share): **A**. Gain over B 1.14-1.15x, C 1.18-1.19x, D 1.00-1.01x, E 1.01-1.02x, F 1.00-1.01x, G 1.01x, H 1.70-1.74x, I 1.01-1.20x, J 1.01-1.43x, K 1.01-1.41x.
- order: the kind of use changes again and again; use: hits count (highest share): **G** (`redis-004`). Gain over A 1.26-1.43x, B 1.37-1.43x, C 1.40-1.42x, D 1.26-1.35x, E 1.28-1.36x, F 1.26-1.36x, H 1.14-1.40x, I 1.06-1.23x, J 1.11-1.25x, K 1.10-1.25x.
- hits: a sender can choose keys with equal hashes; use: hits count (highest share): **F** (`memcached-056`). Gain over A 0.99-1.07x, B 1.00-1.04x, C 1.00-1.07x, D 0.99-1.01x, E 1.06-1.07x, G 1.00-1.06x, H 1.06-1.40x, I 1.07-1.63x, J 1.11-1.63x, K 1.06-1.23x.
- use: a miss costs next to nothing, so only the bookkeeping counts: **A**. Gain over B 0.76-1.19x, C 1.06-1.56x, D 0.95-1.36x, E 0.92-1.35x, F 0.68-1.80x, G 3.2-11x, H 1.79-2.9x, I 2.1-3.4x, J 2.3-3.5x, K 2.4-3.6x. Slower than B in "13000 entries, Zipf and scans: time" (compiled with AVX-512), F in "13000 entries, Zipf 1.1: time" (compiled for plain x86-64).

## Notes

- See the path `cache-eviction-policy` if every new key goes in and only the choice of the entry that leaves is open.
- See the path `split-of-a-cache-for-changing-use` if the size of the window or of the safe part is open.
- See the path `blocks-read-once-through-a-cache` if the entries are blocks that must be unpacked and scans read them once: time is compared there.
- The counters, the bitmap and the remembered keys take room from the entries; the hits were counted at equal memory.
- Not exactly the same result: within which keys stay in the cache: an answer from it is always right.
