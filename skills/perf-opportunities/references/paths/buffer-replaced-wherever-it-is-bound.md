# Buffer replaced wherever it is bound

Problem: A buffer gets new memory, and every place in the tables of bound buffers that names the old one must name the new one.

Search words: rebind, descriptor, dirty, invalidate

## Versions

- **A**: all tables are searched from end to end
- **B** `mesa-027`: each buffer remembers in which kinds of tables it was ever bound; only those are searched
- **C** `dolphin-173`: each table has a bit set of its used places; only those are compared
- **D**: each buffer has an exact list of its places, kept up to date by every binding

## Go straight to

- rate: about one binding for each replacement:
  - Compiled for plain x86-64: **D**. Gain over A 26-42x, B 2.1-3.1x, C 5.2-86x.
  - Compiled with AVX-512 allowed: **B** (`mesa-027`). Gain over A 7.9-12x, C 17-136x, D 1.82-2.6x.
- rate: dozens of bindings for each replacement; shape: a buffer is bound in one kind of table, or a few: **B** (`mesa-027`). Gain over A 1.83-6.3x, C 0.90-32x, D 0.84-6.7x. Slower than C in "1 to 3 kinds, few places used, 30 bindings: ns per step" (compiled for plain x86-64), D in "1 to 3 kinds, few places used, 30 bindings: ns per step" (compiled for plain x86-64).
- rate: dozens of bindings for each replacement; shape: a buffer is bound in every kind of table:
  - Compiled for plain x86-64: **D**. Gain over A 2.4-4.3x, B 1.17-1.93x, C 1.13-5.3x.
  - Compiled with AVX-512 allowed: **B** (`mesa-027`). Gain over A 1.45-1.59x, C 3.0-18x, D 2.4-3.9x.
- Anything else: **B** (`mesa-027`), the best over all measured cases without special needs. Gain over A 1.45-17x.

## Notes

- The new buffer takes over the memory of kinds or the list of the old one.
- Unbinding must take the place out of the list too; a set of kinds may stay too large, that only costs time.
