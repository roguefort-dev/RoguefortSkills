# Table copied for a few reads

Problem: A function needs some entries of a table of numbers that lies in a buffer.

Search words: uniform buffer, shader, ssbo, constant buffer

## Versions

- **A**: the whole table is copied into local memory first, then read
- **B** `faiss-070`: the entries are read where they lie
- **C**: one copy is made before all calls. Not if the calls use different tables, or the table changes.

## Go straight to

- hits: far fewer reads than the table has entries: **B** (`faiss-070`). Gain over A 1.13-43x, C 0.98-1.60x.
- hits: as many reads as the table has entries, or more: **A**. Gain over B 0.93-1.04x, C 0.93-0.95x.
- Anything else: **B** (`faiss-070`), the best over all measured cases without special needs. Gain over A 0.96-43x.

## Notes

- See the path `some-members-of-a-large-structure` if the buffer holds structures.
- The copy was forced to happen here. A compiler often drops a copy that nobody else can see, so look at the machine code first.
- Nobody may write to the buffer during the call, or the versions see different numbers.
