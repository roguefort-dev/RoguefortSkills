# Count by metric name

Problem: Add one to the counter of a metric whose name is made of a fixed part, the name of an object and a status.

## Versions

- **A**: the full name is built for each event and looked up in a map behind one lock
- **B** `kafka-174`: the name is built; a hit takes the lock of the map only for reading
- **C** `envoy-164`: the name is built; each thread has a map of its own in front of the shared one
- **D** `envoy-079`: the parts of the name are numbers made in advance; the pair of numbers is the key of the map behind one lock
- **E** `jemalloc-160`: the owner has a small map, asked with the last part of the name only. Not if the code that counts has no object at hand to which the metric belongs.
- **F** `envoy-161`: the owner holds an array of counters, indexed by the status. Not if the code that counts has no object at hand to which the metric belongs.
- **G** `envoy-161` + `kafka-174`: the same array, once for each thread; whoever reads adds them up. Not if the code that counts has no object at hand to which the metric belongs.

## Go straight to

- threads: 1: **F** (`envoy-161`). Gain over A 35-53x, B 34-51x, C 33-53x, D 6.4-7.3x, E 6.2-6.7x, G 1.00-1.01x.
  - If the code that counts has no object at hand to which the metric belongs: **D** (`envoy-079`). Gain over A 4.9-7.9x, B 4.8-7.7x, C 4.7-8.2x.
- threads: 8; size: up to about 20 owners, so threads often meet at one counter: **G** (`envoy-161` + `kafka-174`). Gain over A 91-118x, B 13-22x, C 8.3-12x, D 54-65x, E 2.8-6.4x, F 1.85-4.7x.
  - If the code that counts has no object at hand to which the metric belongs: **C** (`envoy-164`). Gain over A 8.6-13x, B 1.19-2.6x, D 5.0-7.5x.
- threads: 8; size: about 2,000 owners:
  - Compiled for plain x86-64: **G** (`envoy-161` + `kafka-174`). Gain over A 133x, B 22x, C 20x, D 84x, E 2.8x, F 1.15x.
    - If the code that counts has no object at hand to which the metric belongs: **C** (`envoy-164`). Gain over A 6.5x, B 1.07x, D 4.2x.
  - Compiled with AVX-512 allowed: **F** (`envoy-161`). Gain over A 168x, B 31x, C 18x, D 83x, E 3.0x, G 1.11x.
    - If the code that counts has no object at hand to which the metric belongs: **C** (`envoy-164`). Gain over A 9.3x, B 1.73x, D 4.6x.
- Anything else: **D** (`envoy-079`), the best over all measured cases without special needs.

## Notes

- See the path `metric-kept-under-a-name` if the metric has a fixed name for each object.
- The full name is still needed for the report: build it there from the owner and the status.
- G needs a set of counters for each owner and thread, on cache lines of its own: much memory with many owners.
- E, F and G have counters only for the statuses that are known in advance: give all others a common one.
