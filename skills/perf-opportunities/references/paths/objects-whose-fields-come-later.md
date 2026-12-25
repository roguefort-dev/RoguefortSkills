# Objects whose fields come later

Problem: Objects are made before it is known how many fields they will get; the fields come one by one and are read later.

Search words: size class, hidden class, slack

## Versions

- **A**: a small block with four places for each object, and a growing list for the fields that do not fit
- **B**: a block that is large enough for nearly every object. Takes more memory.
- **C** `v8-163`: the first objects of each kind get spare places; then the size is fixed to the most that was seen. Not if objects that are made at the same place in the program cannot be told from others.
- **D** `netty-060` + `clickhouse-080`: each object gets as many places as the largest one of its kind so far. Not if objects that are made at the same place in the program cannot be told from others.
- **E**: one growing list for all fields of an object

## Go straight to

- use: time counts: **B**. Gain over A 2.1-2.3x, C 1.15-1.51x, D 1.12-1.53x, E 2.1-2.3x.
  - If memory is tight: **C** (`v8-163`). Gain over A 1.52-1.92x, D 0.96-1.02x, E 1.50-1.92x.
    - If objects that are made at the same place in the program cannot be told from others: **A**. Gain over E 0.98-1.01x.
- use: memory counts (fewest bytes per object): **D** (`netty-060` + `clickhouse-080`). Gain over A 1.01-1.22x, B 1.28-1.55x, C 0.87-1.14x, E 1.03-1.29x. Slower than C in "60 objects of a kind, 1 in 10 with more fields: memory" (compiled for plain x86-64).
  - If objects that are made at the same place in the program cannot be told from others: **A**. Gain over B 1.25-1.32x, E 0.99-1.05x.

## Notes

- In C and D a field that does not fit still goes to an extra list, so none is lost.
- If a few objects of a kind are much larger than the rest, D keeps giving the largest size to all.
