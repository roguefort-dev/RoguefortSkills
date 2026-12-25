# Front of a list handed out

Problem: Hand out the first n values of a list as a list of their own and keep the rest.

Search words: truncate

## Versions

- **A**: the front is copied to a new list, the rest is moved to the start
- **B**: the rest is copied to a new list, the front keeps the old memory. Not if a short part must not keep the memory of the whole list.
- **C** `datafusion-101`: the shorter part is copied
- **D** `datafusion-101`: the same, and room that is left over goes back to the allocator
- **E** `h2o-039`: two views of the same memory with a count of its owners. Not if one of the parts must grow or be changed in place. Not if a short part must not keep the memory of the whole list.

## Go straight to

- shape: about one value in 100 handed out: **E** (`h2o-039`). Gain over A 1.17-3761x, B 5.9-15890x, C 1.07-3902x, D 1.21-3766x.
  - If one of the parts must grow or be changed in place: **A**. Gain over B 3.4-16x, C 0.92-1.08x, D 0.96-1.07x.
- shape: half of the list handed out: **E** (`h2o-039`). Gain over A 1.93-9163x, B 1.72-7407x, C 2.0-8856x, D 2.0-8873x.
  - If one of the parts must grow or be changed in place: **B**. Gain over A 1.04-1.46x, C 1.12-1.34x, D 1.13-4.6x.
    - If a short part must not keep the memory of the whole list: **A**. Gain over C 0.92-1.08x, D 0.97-3.2x.
- shape: nearly the whole list handed out: **E** (`h2o-039`). Gain over A 6.4-15660x, B 0.95-32x, C 0.88-27x, D 0.99-92x. Slower than C in "4000000 values, 99% handed out, both parts read" (compiled for plain x86-64).
  - If one of the parts must grow or be changed in place: **C** (`datafusion-101`). Gain over A 6.3-580x, B 1.00-1.32x, D 1.07-9.9x.
- Anything else: **C** (`datafusion-101`), the best over all measured cases without special needs. Gain over A 0.92-580x.

## Notes

- In C and D the part that keeps the memory is at least half of the list. In E the block lives until both parts are gone.
