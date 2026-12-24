# Groups that have all keys

Problem: Find all groups (tables, documents, entities) that hold every one of a few wanted keys.

## Versions

- **A**: every group is asked for each key
- **B**: every group, its keys as bits tested at once
- **C** `bevy-005`: start with the groups of the rarest key, test only those
- **D** `croaring-003`: the group lists of the keys crossed by galloping
- **E** `filament-004`: for each key a bitset of groups, combined with AND
- **F** `bevy-045`: the query is prepared and its result kept, new groups added
- **G** `bevy-045` + `bevy-026`: the same, and a generation number is compared first
- **H** `bevy-045`: the prepared query found through a hash of its keys
- **I** `bevy-045`: prepared query while new groups arrive

## Go straight to

- the same query comes again: **G** (`bevy-045` + `bevy-026`). Faster than A 23-29226x, B 11-15969x, C 1.29-37x, D 2.8-280x, E 1.04-173x, F 0.99-1.47x, H 1.02-7.5x.
- each query is new: **C** (`bevy-005`). Faster than A 17-1581x, B 23-998x, D 2.1-15x, E 0.67-11x. Slower in some cases than E (most in "50000 groups, one key is rare", plain x86-64). The bitsets of E are better with a few thousand groups or fewer and when all keys are common.
- each query is new and all keys are common: **E** (`filament-004`). Faster than A 24-51x, B 7.7-17x, C 9.4-28x, D 26-62x.
- new groups arrive between queries, up to a few thousand groups: **C** (`bevy-005`). Faster than A 46-368x, I 5.3-36x.
- new groups arrive between queries, tens of thousands of groups: **I** (`bevy-045`). Faster than A 950-1151x, C 12-14x.
