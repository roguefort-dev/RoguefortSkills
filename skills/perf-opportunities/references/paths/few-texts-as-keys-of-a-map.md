# Few texts as keys of a map

Problem: Look up a text in a map that has three to eight texts as keys.

Search words: small map, linear search, short string

## Versions

- **A**: the wanted text is hashed; the hash is compared with the stored hashes one by one, then the texts
- **B**: the same hash, but one byte of each stored hash lies in a 64-bit word, and all eight are compared at once
- **C** `dragonfly-006`: no hash: the text is compared with each key, length first
- **D** `dragonfly-006` + `folly-060`: the same, and texts of 4 to 16 bytes are compared with two loads that overlap
- **E** `dragonfly-006`: lengths first; if several keys have the wanted length, the hash and the eight bytes decide
- **F** `dragonfly-006`: texts below 64 bytes as in C; longer ones by length and the first and last four bytes, and by hash if two keys are left
- **G** `duckdb-060`: each text has a header of 16 bytes with its length, its first four bytes and the rest or an address; the header of the wanted text exists already. Not if the wanted text comes without a header that was made before.
- **H** `duckdb-060`: the same, but the header of the wanted text is made at the look-up

## Go straight to

- size: keys of up to about 14 bytes: **G** (`duckdb-060`). Gain over A 1.22-1.89x, B 0.85-1.67x, C 1.70-2.8x, D 1.07-1.89x, E 1.42-2.5x, F 1.70-2.8x, H 1.19-1.64x. Slower than B in "8 keys of 8 bytes, 0% without a match" (compiled for plain x86-64).
  - If the wanted text comes without a header that was made before: **B**. Gain over A 0.99-1.76x, C 1.02-2.6x, D 0.85-1.57x, E 1.07-1.91x, F 1.02-2.6x, H 0.96-1.46x. Slower than D in "3 keys of 3 to 14 bytes, 50% without a match" (compiled for plain x86-64).
- size: keys of 20 to 60 bytes with different lengths: **B**. Gain over A 1.02-1.60x, C 0.96-1.46x, D 0.99-1.48x, E 1.23-1.45x, F 0.96-1.45x, G 0.81-1.46x, H 0.81-1.46x. Slower than G in "8 keys of 20 to 60 bytes, 50% without a match" (compiled for plain x86-64), H in "8 keys of 20 to 60 bytes, 50% without a match" (compiled for plain x86-64).
- size: keys of about 36 bytes; shape: all of one length and with the same start: **A**. Gain over B 0.76-1.10x, C 1.70-2.3x, D 1.74-2.3x, E 1.11-1.63x, F 1.74-2.3x, G 1.85-2.6x, H 1.85-2.5x. Slower than B in "8 keys of 36 bytes, same start, 0% without a match" (compiled for plain x86-64).
- size: keys of 100 bytes and more: **H** (`duckdb-060`). Gain over A 1.38-2.0x, B 1.20-2.4x, C 0.94-2.2x, D 0.97-2.2x, E 1.00-2.9x, F 0.99-1.31x, G 0.99-1.01x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.85-1.76x. Slower than A in "8 keys of 300 bytes, 50% without a match" (compiled with AVX-512).

## Notes

- See the path `short-text-keys-in-a-table` if there are more than a handful of keys.
- See the path `fields-of-messages-found-by-name` if the names are fixed in the program and come in a usual order.
- See the path `trees-that-hold-few-keys` if the maps must keep their keys in order, or there are so many maps that their memory counts.
- The stored header holds the address of a long text, so the text must not move.
