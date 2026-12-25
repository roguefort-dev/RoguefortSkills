# Same name as before

Problem: Tell whether two names are equal, when both are mostly the very same piece of memory.

Search words: intern, pointer comparison, memcmp, string compare

## Versions

- **A**: the lengths are compared, then the bytes
- **B** `sqlite-099`: lengths, then the addresses, and only for different addresses the bytes
- **C** `sqlite-003`: length and hash, then the bytes. Not if no hash is stored with each name.
- **D** `sqlite-003` + `sqlite-099`: length and hash, then the addresses, then the bytes. Not if no hash is stored with each name.

## Go straight to

- size: any: **B** (`sqlite-099`). Gain over A 3.1-3.4x, C 3.2-3.3x, D 0.93-1.03x.

## Notes

- See the path `same-name-in-a-short-list` to find a name in a list.
- See the path `lists-that-share-their-objects` if whole lists are compared, or many of the texts differ or are equal copies.
- Without pairs that have the same address the test of the addresses gains nothing.
- The bytes behind an address must not have changed since the name was made.
- All pairs were equal names here: four in five had the same address, the others the same text at another place. Names that differ were not measured.
