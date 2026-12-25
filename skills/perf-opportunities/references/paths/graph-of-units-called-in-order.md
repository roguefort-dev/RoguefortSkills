# Graph of units called in order

Problem: Run a list of units of different kinds and sizes in a fixed order, each through its function pointer.

Search words: indirect call, type sort

## Versions

- **A**: a loop over the pointers; the units lie where the allocator put them
- **B**: four calls written out in each round
- **C** `haproxy-140`: four calls written out, and the next unit is prefetched before each
- **D** `haproxy-140`: a loop that prefetches the next unit before each call
- **E** `haproxy-140`: a loop that prefetches the unit three places on
- **F** `flycast-018`: 1,024 calls written out, one for each unit of the list, so that each place in the code always calls the same function
- **G** `embree-081`: units of the same kind stand side by side within groups of 16. Not if it is not known which units do not feed each other.
- **H** `sqlite-069`: all units lie one after the other in one block, in the order of the calls. Needs a storage order of its own.

## Go straight to

- size: up to about 1,000 units: **A**. Gain over B 0.95-1.01x, C 0.86-0.99x, D 0.91-1.09x, E 0.89-1.09x, F 0.90-1.00x, G 0.93-1.12x, H 0.93-1.07x. Slower than C in "1000 units, blocks of 16" (compiled with AVX-512), E in "1000 units, blocks of 16" (compiled with AVX-512), F in "1000 units, blocks of 16" (compiled for plain x86-64).
- size: about 20,000 units, larger than the second-level cache: **E** (`haproxy-140`). Gain over A 1.44-1.93x, B 1.40-1.83x, C 1.08-1.27x, D 1.10-1.25x, F 1.47-1.67x, G 1.39-1.78x, H 1.04-1.44x.
- Anything else: **E** (`haproxy-140`), the best over all measured cases without special needs. Gain over A 0.92-1.93x.
