# Load of a polling loop

Problem: A thread calls its services again and again; show which share of its time was useful work.

Search words: busy poll, utilization, tsc, pmd, cpu usage

## Versions

- **A**: the clock is read before and after each call, and the time of all calls is added. Not if some calls find nothing to do: they count as work here.
- **B**: the clock is read before and after each call; the time is added only if the call found work
- **C** `dpdk-152`: the call says whether it found work; if not, neither the second reading nor the sums are made
- **D**: one reading at the end of each call, which is also the start of the next one; added only if the call found work. Not if other work lies between the calls.
- **E**: only one call in 16 is measured, and useful time counts 16 times. Not if every call must be measured, or the load is shown for short times, or the clock is slow and the load must be right within a few points of 100.

## Go straight to

- use: speed counts, and the clock is a cycle counter of the processor: **E**. Gain over A 1.07-3.9x, B 1.07-3.9x, C 1.07-1.96x, D 1.04-1.96x.
  - If every call must be measured, or the load is shown for short times, or the clock is slow and the load must be right within a few points of 100: **C** (`dpdk-152`). Gain over A 1.00-2.0x, B 1.00-2.0x, D 0.97-1.00x.
- use: speed counts, and a reading of the clock takes about 20 ns: **E**. Gain over A 1.43-11x, B 1.43-11x, C 1.42-5.7x, D 1.22-5.6x.
  - If every call must be measured, or the load is shown for short times, or the clock is slow and the load must be right within a few points of 100: **C** (`dpdk-152`). Gain over A 1.01-1.96x, B 1.01-1.97x, D 0.86-0.99x. Slower than D in "clock of the library, 100% of the calls find work" (compiled for plain x86-64).
- use: the load must be right, and the clock is a cycle counter of the processor (fewest points of 100): **E**. Gain over A 0.60-43x, B 0.56-5.0x, C 0.53-3.5x, D 0.99-2.6x. Slower than A in "time stamp counter, 100% of the calls find work: load shown wrong by" (compiled with AVX-512), B in "time stamp counter, 100% of the calls find work: load shown wrong by" (compiled for plain x86-64), C in "time stamp counter, 100% of the calls find work: load shown wrong by" (compiled with AVX-512).
  - If every call must be measured, or the load is shown for short times, or the clock is slow and the load must be right within a few points of 100: **C** (`dpdk-152`). Gain over A 1.08-13x, B 0.69-1.42x, D 0.62-2.0x. Slower than B in "time stamp counter, 2% of the calls find work: load shown wrong by" (compiled with AVX-512), D in "time stamp counter, 20% of the calls find work: load shown wrong by" (compiled for plain x86-64).
- use: the load must be right, and a reading of the clock takes about 20 ns (fewest points of 100): **B**. Gain over A 0.98-65x, C 0.99-1.93x, D 1.23-2.0x, E 1.45-8.9x.
- Anything else: **C** (`dpdk-152`), the best over all measured cases without special needs. Gain over A 1.00-2.0x.

## Notes

- See the path `time-spent-in-short-work` if every piece of work counts and there are no empty calls.
- Error of the load in points of 100, with 0, 2, 20 and 100% useful calls and the cycle counter: A 50, 40, 9 and 2; B 0, 2, 6 and 2; C 0, 3, 4 and 2; D 0, 2 to 3, 3 and 4; E 0, 1, 1 to 2 and 4.
- The same with a clock that takes about 20 ns: A 51, 48, 34 and 17; B 0, 1, 6 and 17 to 18; C 0, 1, 9 and 17 to 18; D 0, 2, 10 and 21 to 22; E 0, 6 to 7, 16 to 17 and 25 to 26. A slow clock is itself a large part of the time: with many useful calls no version is right then.
- A call without work cost about 10 ns with the look for work, and each item found as much.
- E measured by a fixed pattern of 64 calls in which each of the four services comes once. A pattern that fits the number of services badly always meets the same one.
- The errors are those over a million calls. Over a short time E has few measured calls and is further off.
- Not exactly the same result: within the error of the load that is shown, see the notes.
