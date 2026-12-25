# Values of known keys without the keys

Problem: A small value (4 bits) belongs to each key of a set that seldom changes, and only keys of the set are asked for.

Search words: static function, retrieval, perfect hash, ribbon, xor filter

## Versions

- **A**: a hash table that keeps every whole key and compares it
- **B**: a hash table with 16 bits of the hash instead of the key; the few keys that would be mixed up go to a second table with whole keys. Not if keys that are not in the set may be asked for.
- **C** `highway-007`: groups of about 16 keys; a group has for each bit of the value a table of 16 bits and the number of the hash function that fills it without a conflict. Not if keys that are not in the set may be asked for.
- **D** `rocksdb-043`: the value is the exclusive or of three cells of 4 bits, whose places come from the hash. Not if keys that are not in the set may be asked for.
- **E** `highway-007`: a seed of one byte for every two keys sends them to free places; the place holds only the value. Not if keys that are not in the set may be asked for.

## Go straight to

- use: look-ups count: **E** (`highway-007`). Gain over A 1.66-5.6x, B 1.33-3.0x, C 1.14-2.4x, D 0.99-1.68x.
  - If keys that are not in the set may be asked for: **A**.
- use: the tables are made anew again and again: **B**. Gain over A 0.65-1.81x, C 3.6-16x, D 1.69-5.5x, E 1.74-5.0x. Slower than A in "1,000 keys of 16 bytes: build, once" (compiled with AVX-512).
  - If keys that are not in the set may be asked for: **A**.
- use: memory counts (fewest bytes per key): **D** (`rocksdb-043`). Gain over A 55-277x, B 13-17x, C 1.81-3.4x, E 1.67-1.71x.
  - If keys that are not in the set may be asked for: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `fixed-set-of-numbers-asked-often` if the keys are short numbers, or keys outside of the set must be recognised.
- See the path `fixed-set-of-texts-asked-often` if keys outside of the set must be recognised.
- Only A can take in a new key at any time. In the others a new key may mean that all is built again.
- A and B were timed without a test for an empty place, because every key was there: with a missing key their search may never end. If a key can be missing, take A and stop at an empty place.
- The time to build was taken once for each size, so read it as rough.
- For the build of C to E strangers must not choose the keys: two keys with the same hash make it fail or run for ever. The same key twice does so, too.
- With keys of 64 bytes A also has to read and compare the long key, and the others only hash it.
- Not exactly the same result: within keys outside of the set: A, with a test for an empty place, finds that they are missing; C to E give them any value; B can give any value, fail or search for ever.
