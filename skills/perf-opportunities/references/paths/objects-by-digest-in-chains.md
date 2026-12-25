# Objects by digest in chains

Problem: Find an object by its 160-bit digest in a hash table with a chain for each bucket.

Search words: hash chain, git, content hash, tag

## Versions

- **A**: a new object is put at the end of its chain
- **B** `varnish-018`: a new object is put at the front of its chain
- **C** `pcsx2-288`: new objects are put at the end, and an object that is found moves to the front of its chain. Not if several threads look up at the same time.

## Go straight to

- hits: all objects are asked alike: **A**. Gain over B 0.96-1.01x, C 1.01-1.13x.
- hits: most questions are for 1 object in 100, which can be of any age: **C** (`pcsx2-288`). Gain over A 1.60-2.4x, B 1.57-2.4x.
  - If several threads look up at the same time: **A**. Gain over B 0.94-1.00x.
- use: objects are put in: **B** (`varnish-018`). Gain over A 1.39-7.9x.
- hits: most questions are for the newest objects: **B** (`varnish-018`). Gain over A 2.4-3.3x, C 1.06-1.21x.
- Anything else: **B** (`varnish-018`), the best over all measured cases without special needs. Gain over A 0.99-7.9x.

## Notes

- See the path `objects-by-digest-in-a-probed-table` if the table can have open addressing.
- A walks through the whole chain for each new object. Look there for an equal digest at the same time, or it is wasted.
- If the same digest is put in twice, A finds the older object and B the newer one.
