# Elements read from a shared list

Problem: Threads read elements of a list that another thread changes now and then.

## Versions

- **A**: a lock and a reference count for each read
- **B**: a lock for many readers, and a reference count
- **C** `varnish-118`: no lock: read, then check that nothing has changed
- **D** `filament-067` + `crossbeam-007`: no lock; memory is freed when all readers have passed the epoch
- **E** `embree-079`: a counter for each reader thread, checked by the writer
- **F** `duckdb-146` + `aeron-051`: the whole list is copied for a change, readers hold a counted snapshot
- **G** `nats-071`: a private copy for each reader, renewed when a generation number moves

## Go straight to

- several readers, or frequent changes: **D** (`filament-067` + `crossbeam-007`). Faster than A 7.6-402x, B 7.5-274x, C 4.0-43x, E 1.44-1.66x, F 1.9-19x, G 1.26-328x.
- one reader, changes seldom: **G** (`nats-071`). Faster than A 7.0-8.1x, B 6.8-7.8x, C 3.4-4.6x, D 1.03-1.18x, E 1.68-1.92x, F 1.05-1.28x.

## Notes

- D holds only while the reader stays inside its epoch: an element that is kept longer still needs a count of its own.
