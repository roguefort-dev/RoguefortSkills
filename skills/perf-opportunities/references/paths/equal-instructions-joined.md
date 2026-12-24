# Equal instructions joined

Problem: Give each instruction of a program the number of the first one that is equal to it.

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

- size: up to 10,000 instructions: **G** (`filament-014` + `curl-002` + `redis-001` + `tigerbeetle-050`). Gain over A 4.0-6.6x, B 3.4-5.3x, C 3.2-4.9x, D 3.9-6.3x, E 3.2-4.5x, F 2.2-3.2x, H 5.0-8.9x.
- size: 1,000,000 instructions: **F** (`filament-014` + `curl-002` + `redis-001`). Gain over A 1.98-2.1x, B 1.63-1.76x, C 1.48-1.67x, D 1.91-1.99x, E 1.39-1.52x, G 1.01-1.45x, H 2.6-2.7x.
- Anything else: **G** (`filament-014` + `curl-002` + `redis-001` + `tigerbeetle-050`), the best over all measured cases without special needs.

## Notes

- See the path `equal-records-of-several-fields` if the records hold lists of different length.
- The packed key must hold every field that makes two instructions different.
- G needs an upper limit for the number of different instructions before it starts.
