# Features that are mostly off

Problem: Look up or store a number in a table that can also keep statistics, tell a listener and note the uses.

## Versions

- **A**: each call reads the clock, builds the event and prepares all results, then tests who wants them
- **B** `haproxy-032` + `aeron-017`: one test for each feature, and all its work inside the test
- **C** `rocksdb-003`: one test at the top: nothing on, then the plain access; else everything as in A
- **D** `tokio-111`: a global flag "some feature was ever switched on"; until then the plain access, afterwards a test for each feature
- **E** `sqlite-114`: the noted uses go to an object behind a pointer, whose function may do nothing; the other features are tested
- **F** `sqlite-114`: a pointer to a function written for the features that are on now
- **G** `aeron-080`: the features are a type parameter that is chosen once for a whole batch; the loop is inside. Not if the operations come one at a time.

## Go straight to

- use: no feature is on: **G** (`aeron-080`). Gain over A 29-145x, B 3.3-4.9x, C 2.0-3.0x, D 2.1-3.0x, E 3.8-6.5x, F 2.0-3.0x.
  - If the operations come one at a time: **C** (`rocksdb-003`). Gain over A 14-66x, B 1.49-2.2x, D 0.82-1.20x, E 1.81-3.0x, F 0.99-1.21x. Slower than D in "lookup of 1024 entries, nothing on" (compiled with AVX-512).
- use: one feature is on (statistics, a listener or noted uses): **G** (`aeron-080`). Gain over A 1.03-122x, B 1.00-4.5x, C 1.03-122x, D 1.00-5.0x, E 1.02-6.5x, F 1.00-3.9x.
  - If the operations come one at a time: **F** (`sqlite-114`). Gain over A 1.00-41x, B 0.98-1.71x, C 1.00-41x, D 0.99-1.77x, E 0.99-2.2x.
- Anything else: **F** (`sqlite-114`), the best over all measured cases without special needs. Gain over A 1.00-55x.

## Notes

- F must change the pointer whenever a feature is switched on or off, and G must not be in the middle of a batch then.
- In D one use of a feature anywhere ends the short way for the whole process.
- Statistics that read the clock twice for each call cost far more than any of these tests.
- F and G need a function for each set of features that can be on together.
- In C, D, F and G the short way is right only if really every feature is off, also an end of life for entries.
