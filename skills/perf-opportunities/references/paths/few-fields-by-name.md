# Few fields by name

Problem: Take in the few names and values of a request, then look some names up.

Search words: perfect hash, intern, hash table, linear search

## Versions

- **A**: a new hash map for each request
- **B**: one hash map that is emptied and used again, with a short hash
- **C** `dragonfly-006`: a plain list of names and values; the length is compared first, then the bytes
- **D** `pcsx2-202`: an array of pairs, one 64-bit word made from the name and the place of the field
- **E** `postgresql-126`: an array with only the words made from the names, 16 compared at a time
- **F** `haproxy-008`: an array of 64-bit hashes; an equal hash counts as the same name. Goes wrong for some inputs.

## Go straight to

- size: up to about 12 names: **F** (`haproxy-008`). Gain over A 11-19x, B 3.1-4.4x, C 0.84-1.61x, D 1.41-1.75x, E 1.60-2.3x. Slower than C in "1 names" (compiled for plain x86-64).
  - If the input is not known to be harmless: **C** (`dragonfly-006`). Gain over A 11-16x, B 2.6-3.6x, D 1.09-1.67x, E 1.05-2.6x.
- size: about 24 names: **F** (`haproxy-008`). Gain over A 15x, B 2.8-2.9x, C 1.56-1.97x, D 1.74-1.78x, E 1.30-1.33x.
  - If the input is not known to be harmless: **E** (`postgresql-126`). Gain over A 12x, B 2.1-2.2x, C 1.20-1.48x, D 1.33-1.34x.
- size: about 50 to 130 names: **E** (`postgresql-126`). Gain over A 8.4-10x, B 1.16-1.82x, C 2.2-5.3x, D 1.90-3.2x, F 1.08-1.86x.
- Anything else: **E** (`postgresql-126`), the best over all measured cases without special needs. Gain over A 5.2-12x.

## Notes

- See the path `fields-of-messages-found-by-name` if the names are looked up in a record whose fields are known before the messages arrive.
- See the path `same-name-in-a-short-list` if the list stays and is searched many times.
- Use a hash with a secret seed if a hash stands for the name (`haproxy-008`), or a sender can choose names that collide.
- Not exactly the same result: within the trust in a hash: F takes two names with the same 64-bit hash for one, all others compare the texts.
