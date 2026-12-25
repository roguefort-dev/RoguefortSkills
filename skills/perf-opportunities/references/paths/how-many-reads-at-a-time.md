# How many reads at a time

Problem: Decide how many reads, each with steps of work and waits for the disk, may run at the same time on one processor.

Search words: concurrency limit, hill climbing, queue depth, thread pool

## Versions

- **A**: one read at a time
- **B** `haproxy-030`: a fixed limit of 4 reads
- **C** `haproxy-030`: a fixed limit of 16 reads
- **D** `haproxy-030`: a fixed limit of 100 reads
- **E** `varnish-111`: one more read is let in whenever one waits, up to a high limit
- **F** `scylladb-090`: one more read is let in only when all present ones wait for the disk

## Go straight to

- hits: nearly all data are in the cache (fewest ms mean): **F** (`scylladb-090`). Gain over A 1.00-345x, B 1.00-1.19x, C 1.00-1.27x, D 1.01-1.27x, E 1.02-1.27x.
- hits: half of the steps and more go to a disk that serves many requests at once (fewest ms mean): **F** (`scylladb-090`). Gain over A 5.6-1918x, B 1.52-249x, C 1.00-1.02x, D 1.01-1.02x, E 1.01-1.02x.
- hits: half of the steps and more go to a disk that serves one request at a time (fewest ms mean): **B** (`haproxy-030`). Gain over A 1.11-2.0x, C 1.00-1.07x, D 1.01-1.07x, E 1.02-1.07x, F 1.02-1.07x.

## Notes

- See the path `scattered-reads-past-the-file-cache` if the question is whether threads or one thread with many reads.
- These numbers are counted in a model with one processor and a disk of fixed speed. Measure with your own disk.
- Every read that runs holds memory. C, D and E hold as many as their limit allows when many reads wait. F holds few as long as the disk keeps up, but nearly all of them behind a slow disk, so give it an upper limit too.
- If reads arrive faster than the limit lets them end, the queue grows for as long as that lasts. In the model this happens to B when half of the steps or more go to a disk that serves many requests at once, and to A as soon as one step in ten goes there. Their latency in these cases depends on the number of reads.
- Not exactly the same result: within the order in which the reads end.
