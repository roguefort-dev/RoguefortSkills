# Inserts while a table shrinks

Problem: A hash table has just begun to move into a smaller one, a few keys with each call, when many new keys arrive.

Search words: rehash

## Versions

- **A**: the shrink goes on to its end; then the small table grows again, step by step
- **B**: all keys are moved at once into one table that is large enough
- **C** `valkey-002`: the tables change roles: the large one becomes the target again, and the few moved keys are moved back in small steps

## Go straight to

- use: the time of all inserts counts: **C** (`valkey-002`). Gain over A 1.85-2.9x, B 1.07-1.18x.
- use: the slowest inserts count: **C** (`valkey-002`). Gain over A 19-72x, B 5.5-52x.
- Anything else: **C** (`valkey-002`), the best over all measured cases without special needs. Gain over A 1.85-72x.

## Notes

- See the path `shrink-during-many-deletes` to choose the moment of the shrink.
- See the path `entries-hashed-again-on-growth` to move the entries into a larger table.
- The change of roles needs a large table that still has room for the new keys.
- A lookup must search both tables until the move has ended.
