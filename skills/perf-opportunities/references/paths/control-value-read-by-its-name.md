# Control value read by its name

Problem: Read values by name again and again, where each reader nearly always asks for the same name.

Search words: inline cache, variable lookup, intern

## Versions

- **A**: a walk through the list of all entries that compares the names
- **B** `varnish-018`: the same walk; an entry that was found moves to the front of the list. Not if the list must keep its order (it is shown to somebody).
- **C** `astcenc-027`: numbers of the entries move to the front, the entries stay where they are
- **D** `redis-003`: a hash index from name to entry
- **E** `redis-003` + `envoy-088`: the index, and each reader keeps the hash of its name
- **F** `redis-003` + `ppsspp-214`: one last entry for all readers, then the index
- **G** `haproxy-080` + `redis-003`: each reader keeps its entry and compares the name, else the index
- **H** `haproxy-080`: each reader keeps its entry and compares the name, else the walk

## Go straight to

- size: about 10 names: **H** (`haproxy-080`). Gain over A 1.62-1.73x, B 1.60-2.5x, C 1.85-3.0x, D 2.4-2.9x, E 1.07-1.33x, F 2.4-3.0x, G 0.99-1.10x.
- size: 200 names or more; rate: a reader keeps its name: **H** (`haproxy-080`). Gain over A 28-2118x, B 19-835x, C 12-148x, D 2.9-3.6x, E 1.14-1.43x, F 3.1-3.8x, G 0.97-1.04x.
- size: 200 names or more; rate: one reader in ten changes its name each time: **G** (`haproxy-080` + `redis-003`). Gain over A 27-1437x, B 18-158x, C 15-58x, D 2.3-2.5x, E 1.06-1.21x, F 2.4-2.7x, H 3.0-136x.
- Anything else: **G** (`haproxy-080` + `redis-003`), the best over all measured cases without special needs. Gain over A 1.52-2041x.

## Notes

- If entries can be removed or move, a kept entry must be dropped then: count the changes of the list and compare the count.
- The names must be unique: of two entries with the same name, the walk finds the first in the list, an index may find the other.
- B, C and F change shared data when they read: with several threads each needs its own, or a lock.
