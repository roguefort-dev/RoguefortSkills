# Names that begin with wanted prefixes

Problem: List the names of a sorted table that begin with one of some wanted prefixes.

Search words: range scan, b-tree, seek

## Versions

- **A**: each name is compared with each pattern
- **B** `sqlite-022`: the start of each range is searched; the names behind it are tested until one does not fit
- **C** `pebble-008`: start and end of each range are searched, and all names between them are taken without a test
- **D** `nats-008`: a tree of the parts of the names; only wanted branches are entered. Takes more memory.

## Go straight to

- size: any: **C** (`pebble-008`). Gain over A 8.9-2204x, B 6.7-168x, D 4.9-88x.

## Notes

- See the path `names-outside-excluded-prefixes` if the prefixes say what is not wanted.
- See the path `prefixes-of-a-key` if the prefixes of one key are searched.
- The end of a range is the first name behind its start that does not begin with the prefix; search it by halving with that test. A prefix with its last byte raised by one also works, but a last byte of 255 needs care.
- No prefix may lie inside another one, or names are listed twice.
- The tree is made before; that time is not in the numbers.
