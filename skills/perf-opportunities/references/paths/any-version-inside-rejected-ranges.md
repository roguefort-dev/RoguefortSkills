# Any version inside rejected ranges

Problem: Is any version of a sorted list inside one of the sorted, separate ranges?

Search words: interval, range tombstone, mvcc

## Versions

- **A**: the list of all versions inside is made, by a binary search for each; then its length is looked at
- **B** `redis-018`: the list is made by one walk through both lists; then its length is looked at
- **C** `nats-024` + `redis-018`: the walk makes no list and stops at the first hit
- **D** `nats-024` + `pebble-008`: for each entry of the shorter list a binary search in the longer one, until the first hit

## Go straight to

- hits: there is a hit; shape: up to as many ranges as versions, spread over the same numbers: **C** (`nats-024` + `redis-018`). Gain over A 7.1-140x, B 6.1-82x, D 1.02-2.7x.
- hits: there is no hit; size: any: **D** (`nats-024` + `pebble-008`). Gain over A 1.04-34x, B 1.01-14x, C 1.19-9.2x.
- hits: there is a hit; shape: a few ranges of which one is wide, or many more ranges than versions: **D** (`nats-024` + `pebble-008`). Gain over A 3.8-95x, B 3.9-51x, C 1.11-1.46x.
- Anything else: **D** (`nats-024` + `pebble-008`), the best over all measured cases without special needs. Gain over A 1.04-95x.

## Notes

- See the path `versions-inside-rejected-ranges` if the versions themselves are wanted.
