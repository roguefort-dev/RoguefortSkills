# Buckets of a table that grows in steps

Problem: A hash table grows one group of buckets at a time; choose where a key may go, so that a group gets as full as possible before it must grow.

Search words: fingerprint, load factor

## Versions

- **A**: one bucket of slots for each key
- **B** `dragonfly-001`: one bucket and a shared stash
- **C**: two buckets, the first with room is taken
- **D** `dragonfly-002`: two buckets, the emptier one is taken
- **E** `dragonfly-002`: the emptier one, and an entry pushed aside if both are full
- **F** `dragonfly-001`: two buckets and a stash
- **G** `dragonfly-001` + `dragonfly-002`: the emptier one and a stash
- **H** `dragonfly-001` + `dragonfly-002` + `dragonfly-040`: emptier one, push aside, stash and hints

## Go straight to

- use: memory for each entry (fewest bytes): **G** (`dragonfly-001` + `dragonfly-002`). Gain over A 1.81x, B 1.12x, C 1.42x, D 1.21x, E 1.18x, F 1.03x, H 0.99x.

## Notes

- See the path `hash-table-nearly-full` if the speed of look-ups counts.
- Only memory was measured here, not time.
