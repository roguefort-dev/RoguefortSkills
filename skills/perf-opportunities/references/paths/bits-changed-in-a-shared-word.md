# Bits changed in a shared word

Problem: Several threads count in a shared word or change bits in it.

Search words: fetch-add, compare-and-swap, contention

## Versions

- **A**: a loop: load, work out the new value, compare-and-swap, again if another thread was faster
- **B** `haproxy-112`: one atomic addition
- **C** `haproxy-112`: one atomic OR to set and one atomic AND to clear
- **D** `haproxy-112`: one atomic OR, also if the bit is set already
- **E**: a plain load first; the atomic OR only if the bit is missing
- **F** `mimalloc-053`: the bits are cleared by one atomic AND; if one of them was missing, the others are put back

## Go straight to

- use: a counter that threads raise: **B** (`haproxy-112`). Gain over A 0.96-2.8x.
- use: a thread sets and clears a bit of its own: **C** (`haproxy-112`). Gain over A 1.04-2.8x.
- use: a bit is set that is nearly always set already: **E**. Gain over A 3.6-206x, D 3.2-115x.
- use: several bits are taken only if all of them are free: **A**. Gain over F 0.87-1.68x. Slower than F in "4 bits claimed, always free, 4 threads, 64 words" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Measured on x86, where an AND or OR whose old value is used becomes a loop of compare-and-swap itself. F is made for processors that have a single instruction for it; that was not measured.
- With F other threads see free bits as taken for a moment.
- In E a bit that is already set is only read. If the bit tells another thread that data are ready, the OR of D is needed each time: a load does not publish what the thread wrote before.
