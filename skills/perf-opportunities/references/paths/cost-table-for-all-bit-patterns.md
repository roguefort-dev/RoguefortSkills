# Cost table for all bit patterns

Problem: Fill a table with the cost of every number of n bits, where each bit has its own cost for 0 and for 1.

Search words: prefix code, bit cost

## Versions

- **A**: for each entry a loop over its bits
- **B**: one running sum; the entries are visited in an order in which one bit changes at a time
- **C**: each entry from the one without its lowest set bit
- **D** `faiss-037`: the filled part of the table is copied behind itself with the cost of the next bit added
- **E** `faiss-037` + `highway-024`: two small tables for the halves of the bits; each entry is the sum of two of theirs

## Go straight to

- size: any: **D** (`faiss-037`). Gain over A 3.0-113x, B 1.67-22x, C 1.33-16x, E 0.69-3.6x. Slower than E in "16 bits: ns per entry" (compiled with AVX-512).

## Notes

- See the path `costs-asked-by-bit-pattern` if the table is asked only a few times.
- With real numbers the versions add in another order, so the last digits differ; in B the errors add up along the whole table.
