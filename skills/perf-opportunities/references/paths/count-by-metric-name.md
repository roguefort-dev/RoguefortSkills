# Count by metric name

Problem: Add one to the counter of a metric whose name is made of a fixed part, the name of an object and a status.

Search words: prometheus, contention, intern

## Versions

- **A**: the full name is built for each event and looked up in a map behind one lock
- **B** `kafka-174`: the name is built; a hit takes the lock of the map only for reading
- **C** `envoy-164`: the name is built; each thread has a map of its own in front of the shared one
- **D** `envoy-079`: the parts of the name are numbers made in advance; the pair of numbers is the key of the map behind one lock
- **E** `jemalloc-160`: the owner has a small map, asked with the last part of the name only. Not if the code that counts has no object at hand to which the metric belongs.
- **F** `envoy-161`: the owner holds an array of counters, indexed by the status. Not if the code that counts has no object at hand to which the metric belongs.
- **G** `envoy-161` + `kafka-174`: the same array, once for each thread; whoever reads adds them up. Not if the code that counts has no object at hand to which the metric belongs.

## Go straight to

- threads: 1: **F** (`envoy-161`). Gain over A 32-45x, B 32-43x, C 31-48x, D 2.6-3.0x, E 2.8-3.3x, G 1.00-1.01x.
  - If the code that counts has no object at hand to which the metric belongs: **D** (`envoy-079`). Gain over A 12-15x, B 11-15x, C 11-16x.
- threads: 8; size: up to about 20 owners, so threads often meet at one counter: **G** (`envoy-161` + `kafka-174`). Gain over A 94-107x, B 13-33x, C 7.7-8.6x, D 32-43x, E 1.67-4.9x, F 2.0-4.8x.
  - If the code that counts has no object at hand to which the metric belongs: **C** (`envoy-164`). Gain over A 11-14x, B 1.53-3.9x, D 4.2-5.6x.
- threads: 8; size: about 2,000 owners:
  - Compiled for plain x86-64: **F** (`envoy-161`). Gain over A 146x, B 31x, C 20x, D 63x, E 3.7x, G 1.14x.
    - If the code that counts has no object at hand to which the metric belongs: **C** (`envoy-164`). Gain over A 7.4x, B 1.58x, D 3.2x.
  - Compiled with AVX-512 allowed: **G** (`envoy-161` + `kafka-174`). Gain over A 133x, B 19x, C 18x, D 52x, E 3.3x, F 1.12x.
    - If the code that counts has no object at hand to which the metric belongs: **C** (`envoy-164`). Gain over A 7.4x, B 1.05x, D 2.9x.
- Anything else: **D** (`envoy-079`), the best over all measured cases without special needs. Gain over A 2.3-15x.

## Notes

- See the path `metric-kept-under-a-name` if the metric has a fixed name for each object.
- The full name is still needed for the report: build it there from the owner and the status.
- G needs a set of counters for each owner and thread, on cache lines of its own: much memory with many owners.
- E, F and G have counters only for the statuses that are known in advance: give all others a common one.
- The maps were timed with a cheap hash. A hash that resists chosen keys, which many libraries take by default, is slower, and most of all for the short keys of D and E.
