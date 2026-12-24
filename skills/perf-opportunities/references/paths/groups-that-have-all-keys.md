# Groups that have all keys

Problem: Find all groups (tables, documents, entities) that hold every one of a few wanted keys.

## Versions

- **A**: every group is asked for each key
- **B**: every group, its keys as bits tested at once
- **C** `bevy-005`: start with the groups of the rarest key, test only those
- **D** `croaring-003`: the group lists of the keys crossed by galloping
- **E** `filament-004`: for each key a bitset of groups, combined with AND
- **F** `bevy-045`: the query is prepared and its result kept, new groups added. Not if each query is new.
- **G** `bevy-045` + `bevy-026`: the same, and a generation number is compared first. Not if each query is new.
- **H** `bevy-045`: the prepared query found through a hash of its keys. Not if each query is new.
- **I** `bevy-045`: the kept result of a query, and each new group tested once, at the next query. Not if each query is new.

## Go straight to

- hits: one key is rare, or the keys never meet; use: the groups stay the same between queries: **G** (`bevy-045` + `bevy-026`). Gain over A 23-29230x, B 36-15967x, C 1.29-37x, D 2.8-280x, E 1.42-173x, F 1.02-1.47x, H 2.0-7.5x.
  - If each query is new: **C** (`bevy-005`). Gain over A 17-1580x, B 23-999x, D 2.1-15x, E 0.67-11x. Slower than E in "50000 groups, one key is rare" (compiled for plain x86-64).
- hits: all keys are common; use: the groups stay the same between queries: **F** (`bevy-045`). Gain over A 33-54x, B 10-22x, C 13-30x, D 36-72x, E 1.04-1.80x, G 0.92-1.01x, H 1.03-3.1x.
  - If each query is new: **E** (`filament-004`). Gain over A 24-51x, B 7.7-17x, C 9.4-28x, D 26-62x.
- size: up to a few thousand groups; use: new groups arrive between queries: **C** (`bevy-005`). Gain over A 46-368x, I 5.3-36x.
- size: tens of thousands of groups; use: new groups arrive between queries: **I** (`bevy-045`). Gain over A 951-1151x, C 12-14x.
  - If each query is new: **C** (`bevy-005`). Gain over A 79-81x.
- Anything else: **C** (`bevy-005`), the best over all measured cases without special needs.

## Notes

- See the path `common-ids-of-several-lists` if there are only sorted lists of ids and no groups that can be asked.
- F to I hold only while no old group is removed and none gains or loses a key; else correct the kept list.
- A query without keys matches every group: C, D and E need a case of their own for it.
