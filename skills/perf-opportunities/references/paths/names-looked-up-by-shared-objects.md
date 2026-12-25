# Names looked up by shared objects

Problem: Look up texts in a hash table, where the text asked for is often the object that is the key.

Search words: pointer comparison, intern, hash code, cached hash

## Versions

- **A**: the text is hashed, then compared with the content of each key on the way
- **B** `seastar-005`: the hash also stands in the slot and is compared before the content
- **C** `seastar-005`: the hash is kept in the text object too, so it is computed once
- **D** `seastar-005` + `sqlite-099`: the same, and the addresses are compared before all else
- **E** `sqlite-099`: the text is hashed each time; the addresses are compared before the content

## Go straight to

- hits: the keys themselves are asked for: **D** (`seastar-005` + `sqlite-099`). Gain over A 2.7-18x, B 2.4-17x, C 1.65-4.0x, E 2.0-15x.
- hits: equal copies are asked for: **C** (`seastar-005`). Gain over A 1.67-3.7x, B 1.39-3.6x, D 0.98-1.02x, E 1.72-3.7x.
- Anything else: **D** (`seastar-005` + `sqlite-099`), the best over all measured cases without special needs. Gain over A 1.64-18x.

## Notes

- A text that changes must clear its kept hash; if several threads use the same text, the kept hash must be an atomic field. The times are for objects that were hashed before.
- Names that are not in the table were not measured.
