# Groups that have all keys

Problem: Find all groups (tables, documents, entities) that hold every one of a few wanted keys.

Search words: intersection, archetype, posting list, ecs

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

- hits: one key is rare, or the keys never meet; use: the groups stay the same between queries: **G** (`bevy-045` + `bevy-026`). Gain over A 25-28426x, B 35-15874x, C 1.29-35x, D 2.7-277x, E 1.45-158x, F 0.99-1.47x, H 1.42-2.4x.
  - If each query is new: **C** (`bevy-005`). Gain over A 17-1603x, B 23-1008x, D 2.1-15x, E 0.62-8.7x. Slower than E in "50000 groups, one key is rare" (compiled with AVX-512).
- hits: all keys are common; use: the groups stay the same between queries: **F** (`bevy-045`). Gain over A 31-55x, B 11-22x, C 14-30x, D 37-72x, E 1.04-1.79x, G 0.91-1.00x, H 0.98-1.83x.
  - If each query is new: **E** (`filament-004`). Gain over A 21-51x, B 7.5-19x, C 9.7-28x, D 25-61x.
- size: up to a few thousand groups; use: new groups arrive between queries: **C** (`bevy-005`). Gain over A 43-363x, I 6.1-36x.
- size: tens of thousands of groups; use: new groups arrive between queries: **I** (`bevy-045`). Gain over A 973-1272x, C 12-16x.
  - If each query is new: **C** (`bevy-005`). Gain over A 80-81x.
- Anything else: **C** (`bevy-005`), the best over all measured cases without special needs. Gain over A 1.80-1603x.

## Notes

- See the path `common-ids-of-several-lists` if there are only sorted lists of ids and no groups that can be asked.
- F to I hold only while no old group is removed and none gains or loses a key; else correct the kept list.
- A query without keys matches every group: C, D and E need a case of their own for it.
