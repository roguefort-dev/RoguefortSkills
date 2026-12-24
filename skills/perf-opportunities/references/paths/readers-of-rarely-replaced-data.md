# Readers of rarely replaced data

Problem: Many threads read data that is replaced seldom.

## Versions

- **A**: one shared count of readers
- **B** `embree-079`: a counter for each reader thread
- **C**: a mutex
- **D**: a read-write lock
- **E** `crossbeam-066`: a read-write lock for each thread, the writer takes all
- **F** `duckdb-146`: a counted snapshot taken for each read
- **G** `nats-071` + `varnish-109`: each thread keeps its own reference and compares a generation number
- **H** `lmdb-044`: each thread writes the version it reads into a slot of its own

## Go straight to

- data replaced seldom: **G** (`nats-071` + `varnish-109`). Faster than A 1.34-62x, B 1.34-1.57x, C 1.7-295x, D 1.92-184x, E 2.1-2.5x, F 3.5-407x, H 1.06-1.25x.
- data replaced after a few hundred reads, several threads: **H** (`lmdb-044`). Faster than A 16-44x, B 1.33-1.55x, C 68-195x, D 32-98x, E 1.89-4.9x, F 85-349x, G 0.94-2.0x.

## Notes

- The old data lives until each thread has read again (G); with H the writer knows when it can go.
- In a language with a garbage collector (Go, Java, C#) and for data that is never changed in place, one atomic pointer to the current version is enough: readers load it, the writer stores a new one, the collector frees the old. This was not part of the measurements; see `nginx-111` and `netty-114`.
