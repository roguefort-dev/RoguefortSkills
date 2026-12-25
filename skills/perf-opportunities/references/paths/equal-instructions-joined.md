# Equal instructions joined

Problem: Give each instruction of a program the number of the first one that is equal to it.

Search words: value numbering, common subexpression, hash consing

## Versions

- **A**: the hash takes one field after the other; one search looks for the key, and a second one with a new hash inserts it
- **B** `tigerbeetle-028`: the hash of the search is passed on to the insertion
- **C** `redis-001` + `aeron-014`: one call finds the entry or inserts it
- **D** `filament-014`: the fields are packed without gaps before they are hashed, still with two searches
- **E** `filament-014` + `redis-001`: packed fields, and one call that finds or inserts
- **F** `filament-014` + `curl-002` + `redis-001`: the key is two words, compared at once; the hash is two multiplications; one call finds or inserts
- **G** `filament-014` + `curl-002` + `redis-001` + `tigerbeetle-050`: the same, and the table has its full size from the start
- **H** `redis-001`: the map of the library with its entry call

## Go straight to

- size: up to 10,000 instructions: **G** (`filament-014` + `curl-002` + `redis-001` + `tigerbeetle-050`). Gain over A 3.9-6.4x, B 3.3-5.3x, C 3.1-4.8x, D 3.8-6.3x, E 2.9-4.4x, F 1.94-2.6x, H 2.3-4.0x.
- size: 1,000,000 instructions: **F** (`filament-014` + `curl-002` + `redis-001`). Gain over A 1.95-2.0x, B 1.61-1.71x, C 1.47-1.62x, D 1.90-1.99x, E 1.38-1.51x, G 1.00-1.42x, H 1.32-1.50x.
- Anything else: **G** (`filament-014` + `curl-002` + `redis-001` + `tigerbeetle-050`), the best over all measured cases without special needs. Gain over A 1.39-6.4x.

## Notes

- See the path `equal-records-of-several-fields` if the records hold lists of different length.
- See the path `find-equal-subtrees` if whole trees are compared, and the children have no numbers yet.
- The packed key must hold every field that makes two instructions different.
- G needs an upper limit for the number of different instructions before it starts.
