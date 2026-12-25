# Results that are mostly ok

Problem: Give back the result of a function that nearly always says "ok", through several layers.

Search words: error handling, exception, status

## Versions

- **A**: a record with a code and a text
- **B**: a pointer to such a record on the heap; null means ok
- **C** `abseil-101`: one word: the lowest bit says whether it holds the code itself or the address of a record on the heap
- **D** `tokio-047`: ok, a reference to a fixed record made beforehand, or a record on the heap. Not if codes without a text are not known when the program is written.

## Go straight to

- rate: at most 1 call in 100 fails: **A**. Gain over B 0.93-0.96x, C 0.91-0.96x, D 0.92-0.96x.
- rate: half of the calls fail; shape: a code without a text: **C** (`abseil-101`). Gain over A 1.23-1.24x, B 2.6x, D 0.97-0.99x.
- rate: half of the calls fail; shape: a code with a text: **A**. Gain over B 1.31x, C 1.30-1.31x, D 1.31x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `errors-through-several-layers` if the choice is between a thrown and a returned error.
- Size of the result: A 32 bytes, B and C 8, D 16. Smaller results also save room where they are stored; that was not timed.
- C needs records at even addresses and code that handles raw pointers.
