# Reads for a server with an empty cache

Problem: Spread reads over servers that hold the same data, when one of them has just started and its cache is empty.

Search words: load balancing, two choices, warm up, replica

## Versions

- **A**: every server gets the same share
- **B** `envoy-146` + `haproxy-005`: two servers are drawn, and the one with fewer open reads is taken
- **C** `envoy-146` + `haproxy-005`: two servers are drawn, and the one with the smaller product of mean time and open reads is taken. Not if the new server has to take its full share of the reads soon.
- **D** `scylladb-100`: shares in proportion to 1 / (1 - hit rate), told once a second; hit rates count as 0.95 at most
- **E** `scylladb-100`: the same, but no server gets less than a tenth of an even share
- **F** `scylladb-100`: the same as D without the limit of 0.95. Not if the new server has to take its full share of the reads soon.

## Go straight to

- use: misses on the disks count; hits: one server is cold (fewest thousand misses): **C** (`envoy-146` + `haproxy-005`). Gain over A 1.42-3.1x, B 1.39-2.7x, D 1.36-2.1x, E 1.37-2.1x, F 1.18-1.46x.
  - If the new server has to take its full share of the reads soon: **D** (`scylladb-100`). Gain over A 1.04-1.46x, B 1.00-1.30x, E 1.00-1.03x.
- use: mean time of a read counts; hits: one server is cold (fewest ms mean): **C** (`envoy-146` + `haproxy-005`). Gain over A 2.1-97x, B 1.19-2.1x, D 1.18-1.72x, E 1.18-1.74x, F 1.09-1.30x.
  - If the new server has to take its full share of the reads soon: **D** (`scylladb-100`). Gain over A 1.71-64x, B 1.00-1.23x, E 1.00-1.02x.
- use: seconds until the cold server is warm count (fewest s until warm): **A**. Gain over B 2.1-3.1x, C 2.4-7.3x, D 2.4-4.5x, E 2.4-4.3x, F 2.4-7.3x.

## Notes

- See the path `pool-for-each-request` if the choice is between pools of memory.
- See the path `server-for-the-next-request` if all servers are warm, or one is slow or fails.
- Nothing was timed: a model counted this, with 0.1 ms for a hit, 5 ms for a miss and a disk that serves 8 misses at once.
- Warm means nine reads in ten found in the cache; in the model a cache gets there after about 12,500 misses that were served. The model stops after 60 s; a server that was not warm by then counts as 60 s.
- C starves the cold server: after a minute it still found less than one read in twenty in its cache, so there is one server less for a long time. With F it was not warm after the minute either, and with D and E only if many reads came.
- A is the quickest way to a warm cache, but the reads that go to the cold server wait in a long line at its disk.
