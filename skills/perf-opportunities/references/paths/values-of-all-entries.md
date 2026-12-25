# Values of all entries

Problem: Read the values of all entries of a table in order, when the table must also tell the owner of each entry.

Search words: cache miss, storage layout, indirection, array of structs

## Versions

- **A**: a word beside each entry names its owner; one loop runs over the whole table
- **B** `jemalloc-033`: blocks of 8 words with the owner in the first one. Needs a storage order of its own.
- **C** `jemalloc-033`: blocks of 64 words with the owner in the first one. Needs a storage order of its own.
- **D** `nginx-039`: one word in front of each run names the owner, and the upper 16 bits of an entry hold its distance to it. Not if a value needs more than 48 bits. Needs a storage order of its own.
- **E** `nginx-039` + `postgresql-068`: the owner itself lies in front of its entries, and the entries hold their distance to it. Not if a value needs more than 48 bits. Needs a storage order of its own.

## Go straight to

- shape: an owner has only a few entries: **A**. Gain over B 4.5-6.1x, C 5.3-6.7x, D 4.3-5.7x, E 4.2-5.3x.
- shape: an owner has dozens of entries or more: **D** (`nginx-039`). Gain over A 1.28-1.92x, B 2.3-4.7x, C 1.51-1.99x, E 1.01-1.34x.
  - If a value needs more than 48 bits: **A**. Gain over B 1.22-3.6x, C 0.84-1.56x. Slower than C in "10 to 200 entries each, 64000 KB: all values in order" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `owner-of-an-entry` if entries are read at random with their owners.
- A plain array of the values with a list of first entries (F in owner-of-an-entry) was not measured here. It has nothing between the values, so try it first if owners are rarely asked for.
