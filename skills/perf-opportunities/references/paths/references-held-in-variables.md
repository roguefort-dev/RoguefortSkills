# References held in variables

Problem: An interpreter copies counted references between variables, arguments and shared cells.

Search words: reference count, refcount, borrow

## Versions

- **A**: every variable that gets or loses a reference changes the count in the object
- **B** `wasmtime-026`: variables are not counted; loaded and new objects go into a table of 256 with one count, and a full table is compared with all variables. Not if not every variable that holds a reference can be found at any time.
- **C** `wasmtime-026`: the same with a table of 8,192. Not if not every variable that holds a reference can be found at any time.
- **D** `tokio-064`: arguments are lent and not counted, as the caller keeps its reference; all other variables are counted

## Go straight to

- size: any: **C** (`wasmtime-026`). Gain over A 1.16-1.64x, B 0.99-1.10x, D 1.06-1.53x.
  - If not every variable that holds a reference can be found at any time: **A**. Gain over D 0.85-0.95x. Slower than D in "500 cells, mostly loads and new objects, per step" (compiled for plain x86-64).

## Notes

- See the path `object-shared-by-all-calls` if functions of a compiled program get the object as an argument.
- See the path `handle-passed-to-a-call` if the caller surely holds the object until the function returns.
- C let up to a few thousand objects wait for their release, B fewer than a hundred. If objects are large or hold other things open, that counts.
- In B and C the table must grow when it stays full after a comparison, or each load starts another one.
- In D an argument must not be overwritten by the function that got it.
- If not every variable can be found, compare A with D: D was a little ahead in every case.
- Not exactly the same result: within the time of release: B and C release objects later.
