# Lists that share their objects

Problem: Compare two lists of texts place by place, where equal texts are often the same object.

Search words: intern, pointer comparison, memcmp

## Versions

- **A**: the contents are compared
- **B** `sqlite-099`: the addresses are compared first, then the contents
- **C** `sqlite-099` + `seastar-005`: the addresses, then hashes that are kept in the objects, then the contents
- **D** `sqlite-099`: the lengths and the first 8 letters, then the contents
- **E** `sqlite-099`: the addresses, then the lengths and the first 8 letters, then the contents
- **F** `postgresql-111`: only the addresses, because each text exists once. Not if equal texts can exist as two objects.

## Go straight to

- hits: the same object, or half of them equal copies: **B** (`sqlite-099`). Gain over A 1.27-5.5x, C 1.13-1.50x, D 1.44-5.9x, E 0.92-1.13x, F 0.99-1.00x.
- hits: only equal copies: **A**. Gain over B 1.00-1.06x, C 1.14-1.23x, D 1.06-1.13x, E 1.04-1.13x.
- hits: half the same object, the others different at the beginning: **F** (`postgresql-111`). Gain over A 3.8-7.6x, B 2.0-2.4x, C 1.86-2.4x, D 3.3-6.5x, E 1.37-1.43x.
  - If equal texts can exist as two objects: **E** (`sqlite-099`). Gain over A 2.7-5.5x, B 1.42-1.73x, C 1.30-1.72x, D 2.4-4.7x.
- hits: half the same object, the others different only at the end: **F** (`postgresql-111`). Gain over A 4.5-8.5x, B 2.2-4.1x, C 1.93-2.2x, D 4.0-8.9x, E 1.47-4.2x.
  - If equal texts can exist as two objects: **C** (`sqlite-099` + `seastar-005`). Gain over A 2.2-4.2x, B 1.04-2.0x, D 1.86-4.5x, E 0.72-2.1x. Slower than E in "8 letters, lists, half the same object, half different in the last letter" (compiled with AVX-512).
- Anything else: **E** (`sqlite-099`), the best over all measured cases without special needs. Gain over A 0.88-5.5x. Slower than A in "8 letters, lists, all equal copies" (compiled with AVX-512).

## Notes

- See the path `names-looked-up-by-shared-objects` if a text is looked up in a table.
- See the path `same-name-as-before` if two single names are compared, not two lists, and the same piece of memory is the usual case.
- A text that changes must clear its kept hash; if several threads compare the same texts, the kept hash must be an atomic field. The times of C are for texts that were hashed before.
