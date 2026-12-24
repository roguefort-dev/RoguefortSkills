# Hash table churn deletions

Problem: Keep an open-addressing table fast while entries are added and deleted all the time.

## Versions

- **A**: deleted slots are marked and not counted when the table decides to rebuild
- **B** `capnp-011`: deleted slots count as filled; the rebuild takes the size for the live entries
- **C** `capnp-011` + `hashbrown-017`: the same, but if the live entries fill more than a third of the slots at a rebuild, the table doubles (so 200,000 live entries get 1,048,576 slots, where B gives 524,288)
- **D** `box2d-010`: no marks: later entries are shifted back

## Go straight to

- any size, memory for a full step to spare: **C** (`capnp-011` + `hashbrown-017`). Faster than A 1.52-20x, B 0.99-1.58x, D 0.88-1.41x. Slower in some cases than D (most in "live 200000 lookups/op 8", plain x86-64).
- deletions without marks wanted: **D** (`box2d-010`). Faster than A 1.34-2.8x, B 1.16-1.38x. At 5,000 entries counting the marks was faster.
