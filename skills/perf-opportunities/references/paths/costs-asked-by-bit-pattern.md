# Costs asked by bit pattern

Problem: Get the summed cost of the bits of many numbers, for costs that change after a while, so that a table must be built again.

Search words: prefix code, bit cost

## Versions

- **A**: no table: a loop over the bits for each question
- **B** `faiss-037`: a table for all bit patterns, built by doubling, then one read for each question
- **C** `highway-024` + `faiss-037`: a small table for each half of the bits, two reads and one addition for each question

## Go straight to

- size: 8 bits; rate: 16 questions or more for each table: **B** (`faiss-037`). Gain over A 1.51-10x, C 1.24-1.72x.
- size: 12 to 16 bits; rate: clearly fewer questions than the table has entries: **C** (`highway-024` + `faiss-037`). Gain over A 1.11-11x, B 1.27-42x.
- size: 12 to 16 bits; rate: about as many questions as the table has entries, or more: **B** (`faiss-037`). Gain over A 9.9-15x, C 1.20-1.72x.
- Anything else: **C** (`highway-024` + `faiss-037`), the best over all measured cases without special needs. Gain over A 1.11-11x.

## Notes

- See the path `cost-table-for-all-bit-patterns` for how to fill the table.
- With real numbers the versions add in another order, so the last digits differ.
