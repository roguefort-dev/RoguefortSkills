# Idle connections that grow old

Problem: Take the entries that were idle too long out of a pool that is in the order of last use; new ones come in at the other end.

Search words: lru, timeout, eviction

## Versions

- **A**: a new list of the entries that stay
- **B**: one pass that moves the entries that stay down inside the list
- **C**: the first entry is removed again and again while it is too old; each time the rest moves down. Not if the entries do not stand in the order of their last use.
- **D** `kafka-007`: the oldest entry is looked at first; only if it is too old, one pass over all. Not if the entries do not stand in the order of their last use.
- **E** `pebble-008`: a search by halves finds the first entry that stays, and the rest is moved down once. Not if the entries do not stand in the order of their last use.
- **F** `kafka-007` + `pebble-008`: the oldest is looked at first, then the search by halves. Not if the entries do not stand in the order of their last use.
- **G**: a ring; entries are taken from its old end while they are too old. Not if the entries do not stand in the order of their last use.

## Go straight to

- rate: nothing or about one entry in 100 is too old at each cleaning: **G**. Gain over A 36-276288x, B 7.7-23598x, C 1.38-461x, D 1.10-18x, E 4.6-25x, F 1.07-25x.
  - If the entries do not stand in the order of their last use: **B**. Gain over A 2.6-23x.
- rate: about a fifth is too old at each cleaning: **G**. Gain over A 2.3-9.8x, B 1.09-1.21x, C 6.5-511x, D 1.10-1.45x, E 0.86-1.77x, F 0.88-1.79x. Slower than E in "100 entries, 20% expired" (compiled for plain x86-64), F in "10000 entries, 20% expired" (compiled with AVX-512).
  - If the entries do not stand in the order of their last use: **B**. Gain over A 1.98-8.3x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.98-23x.

## Notes

- See the path `idle-connection-to-take` for the choice of the connection for the next request.
- The entries of a ring can lie in two pieces, so it cannot be handed on as one array.
