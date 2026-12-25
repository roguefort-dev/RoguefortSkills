# Parts of a ring that end out of order

Problem: Several threads claim one or several places in a ring, fill them and announce them to a reader; some need longer than others.

Search words: mpsc, commit, reserve, tail, compare-and-swap

## Versions

- **A**: the claims are announced in turn: a thread that is done waits until all before it are done
- **B**: the last one announces: whoever finds that nobody else is at work moves the position over all claims
- **C** `dpdk-107`: each thread marks its claim as done; whoever gets a flag moves the position over all marked claims, the others go on
- **D** `crossbeam-044`: each item has a number that tells the reader when it is there; there is no common position. Not if the items have no room for a number, or the reader must see one common position.

## Go straight to

- threads: 1 writer; size: claims of 1 place: **D** (`crossbeam-044`). Gain over A 1.63-5.8x, B 2.2-8.9x, C 2.1-8.6x.
  - If the items have no room for a number, or the reader must see one common position: **A**. Gain over B 1.33-1.66x, C 1.28-1.50x.
- threads: 1 writer; size: claims of 8 places: **A**. Gain over B 1.38-2.4x, C 1.17-2.4x, D 0.94-2.2x.
- threads: 2 writers; rate: all claims take about equally long: **D** (`crossbeam-044`). Gain over A 1.20-1.70x, B 1.52-2.2x, C 1.53-2.2x.
  - If the items have no room for a number, or the reader must see one common position: **A**. Gain over B 1.26-1.31x, C 1.27-1.38x.
- threads: 2 writers; rate: one claim in 64 takes 2 us longer: **D** (`crossbeam-044`). Gain over A 1.77-4.4x, B 1.55-3.7x, C 0.90-2.0x. Slower than C in "2 writers, 8 places each, one claim in 64 is slow" (compiled with AVX-512).
  - If the items have no room for a number, or the reader must see one common position: **C** (`dpdk-107`). Gain over A 1.97-2.3x, B 1.58-1.93x.
- threads: 5 or more writers, also on fewer cores: **D** (`crossbeam-044`). Gain over A 1.17-4.7x, B 1.29-4.5x, C 0.96-2.3x.
  - If the items have no room for a number, or the reader must see one common position: **C** (`dpdk-107`). Gain over A 0.91-2.3x, B 1.13-2.4x.
- Anything else: **C** (`dpdk-107`), the best over all measured cases without special needs. Gain over A 0.41-2.3x. Slower than A in "1 writer, 8 places each, even" (compiled with AVX-512).

## Notes

- See the path `one-ring-for-several-senders` if each sender claims one place, the work in it is short, and an atomic addition can claim it.
- All versions claimed places with compare-and-swap and went on with the value that a failed one returns (`haproxy-111`).
- In C a thread that lets go of the flag must look once more whether the next claim has been marked meanwhile, or that claim stays unseen. Between setting a mark and trying the flag, and between letting go and this look, a full fence must stand; on x86-64 the exchange for the flag is one.
- B needs a limit for the claims that are open, or the position never moves while somebody is always at work. Here it was a quarter of the ring.
- The numbers of D made an item 16 bytes instead of 8.
- With one writer a claim needs no compare-and-swap; it was made here all the same.
- Not exactly the same result: within the order between items of different threads; those of one thread stay in order.
